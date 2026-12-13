# -*- coding: utf-8 -*-
"""断卦报告渲染：一份结构化断语 → Markdown + 自包含 HTML 双格式。

设计要点
--------
1. **单一数据源**：`build()` 先把 payload（duan-v1）+ 盘面 + 推理链整理成一个文档模型，
   md 与 html 都由这个模型渲染，保证两版内容不会漂移。
2. **对外降噪**：渲染前统一过 `_public()`，去掉规则编号、Det/Sto/Und、脚本命令、`文件:行号`；
   证据只留书名（可到篇名）。内部校验信息不进报告，留给 gate_report / trace。
3. **HTML 自包含**：样式内联，无外链、无 JS 依赖，可直接发人/截图/打印。

用法
----
  python scripts/report.py --payload draft.json --out report
  python scripts/report.py --payload draft.json --pan pan.json --method 小六壬 --out report
  python scripts/report.py --payload draft.json --method 梅花 --chain --out report --strict

  from util import report
  doc = report.build(payload, pan=pan, chain=chain, meta={"问事": "..."})
  report.write(doc, "report")        # -> workplace/report/report.md / report.html
"""
import base64
import datetime as _dt
import html as _html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
for _p in (os.path.join(ROOT, "scripts"), os.path.join(ROOT, "scripts", "libs")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

# 对外正文不得出现的内部标识（与 gate/review.py 的 R-RV-08 同口径）
# 对外正文不得出现的内部标识——**替换而非删除**（删了就是丢内容）；
# 唯一例外是内部层标签 `[代码]` 等，它们是纯标注、无信息含量，直接剥离。
_LEAK_PATTERNS = [
    # 底稿把 payload 的英文字段名直接写进正文（风险边界里的 limitation）
    (re.compile(r"\*{0,2}limitation\*{0,2}\s*[：:]"), "**本盘边界**："),
    (re.compile(r"\blimitation\b"), "本盘边界"),
    (re.compile(r"R-[A-Z]{2,}(?:-[A-Z]{2,})*-\d{2,}"), "断法规则"),
    (re.compile(r"\bDet\b"), "事实层"),
    (re.compile(r"\bSto\b"), "随机可复现"),
    (re.compile(r"\bUnd\b"), "流派存疑"),
    (re.compile(r"cast\.py"), "起盘脚本"),
    # 厚解读底稿的内部证据层标签（反引号包裹或裸写），对外一律剥离
    (re.compile(r"`?\[(代码|映照|原文推演|逻辑|规则推演)\]`?\s*"), ""),
    (re.compile(r"--(?:time|json|html|review|strict|ref|no-gate|out|multi|with-data|report-from|manifest)\b"), "起盘参数"),
    (re.compile(r"[\w\u4e00-\u9fa5\[\]]+\.txt[）)]?\s*:\s*\d+(?:\s*-\s*\d+)?"), "（原文定位见附录）"),
    # ===== 厚解读底稿的写作者用语：对外一律剥离 =====
    # 1) 内部字段编号 F01–F35：整句对照、括号注释、引用前缀、裸编号
    (re.compile(r"F\s*编号对照[：:][^。\n]*"), ""),
    (re.compile(r"[（(]\s*(?:依|见|按)\s*F\d{2}[^）)]*[）)]"), ""),
    (re.compile(r"[（(]\s*F\d{2}[^）)]*[）)]"), ""),
    (re.compile(r"(?:依|见|按)\s*F\d{2}\s*[–—-]\s*(?:依\s*)?F\d{2}"), ""),
    (re.compile(r"(?:依|见|按)\s*F\d{2}(?:\s*[/、／]\s*F\d{2})*"), ""),
    (re.compile(r"(?<![A-Za-z])F\d{2}(?:\s*[/、／–—-]\s*F?\d{2})*"), ""),
    # 2) 典籍行号定位（考据用，读者不需要）
    (re.compile(r"[（(]\s*第\s*\d+\s*[–—-]\s*\d+\s*行\s*[）)]"), ""),
    (re.compile(r"[（(]\s*第\s*\d+\s*行\s*[）)]"), ""),
    (re.compile(r"[（(]\s*\d+\s*[–—-]\s*\d+\s*行\s*[）)]"), ""),
    (re.compile(r"\.(?:md|txt)\s*[:：]\s*\d+(?:\s*-\s*\d+)?"), "（原文定位见附录）"),
    (re.compile(r"[\w\u4e00-\u9fa5\[\]·]+\.txt"), "原文"),
    (re.compile(r"第\s*\d+\s*(?:[–—-]\s*\d+\s*)?行"), ""),
    # 3) 技术约束括号：字符画宽度、表格列数
    (re.compile(r"[（(]\s*宽\s*[≤<]?\s*[\d ]+[）)]"), ""),
    (re.compile(r"[（(]\s*(?:八列|七列|八\s*列)[^）)]*[）)]"), ""),
    # 4) 起盘脚本用语 → 读者可读的盘面说法（先长后短，最后兜底）
    (re.compile(r"脚本原始输出|脚本原始"), "原始排盘"),
    (re.compile(r"脚本内部分段|脚本分段推理"), "分段参考"),
    (re.compile(r"脚本内部|脚本两套口径"), "排盘口径"),
    (re.compile(r"脚本错误|脚本误判"), "排盘分歧"),
    (re.compile(r"手动补排"), "校正排盘"),
    (re.compile(r"机器给的综合分"), "综合评分"),
    (re.compile(r"YOU_NIAN\s*\[[^\]]*\]"), "游年表"),
    (re.compile(r"\bYOU_NIAN\b"), "游年表"),
    (re.compile(r"排盘代码"), "排盘"),
    (re.compile(r"\b(?:lunar_python|sxtwl)\b"), "排盘库"),
    (re.compile(r"\bdirection\s*参数|\bdirection\b"), "坐向参数"),
    (re.compile(r"起盘脚本"), "排盘"),
    (re.compile(r"脚本散文未报"), "盘面未单列"),
    (re.compile(r"脚本未直出"), "盘面未列"),
    (re.compile(r"脚本直出"), "盘面原值"),
    (re.compile(r"脚本默认"), "默认排法"),
    (re.compile(r"脚本口径"), "盘面口径"),
    (re.compile(r"脚本输出"), "排盘结果"),
    (re.compile(r"脚本自标"), "盘面自标"),
    (re.compile(r"脚本未判"), "盘面未判"),
    (re.compile(r"脚本判"), "盘面判"),
    (re.compile(r"脚本给的"), "盘面给的"),
    (re.compile(r"脚本"), "排盘"),
    (re.compile(r"python\s+scripts[^\s）)，。<]*"), ""),
    (re.compile(r"scripts/libs[^\s）)，。<]*"), ""),
    # 5) 脚本实跑回显（命令、参数、schema、种子、源码定位）：读者不需要看这些
    (re.compile(r"[（(][^）)]*(?:实跑|--json|schema=|seed=|paifa=|\.py|\.json)[^）)]*[）)]"), ""),
    (re.compile(r"实跑输出[「“][^」”]*[」”]"), ""),
    (re.compile(r"另跑\s*(?:<code>\s*</code>)?\s*(?:的\s*)?(?:<code>[^<]*</code>)?[^，。；）]*[）)]?"), ""),
    (re.compile(r"`?[\w./\\-]+\.py`?(?:\s*[:：]\s*\d+(?:\s*-\s*\d+)?)?"), ""),
    (re.compile(r"`?[\w./\\-]+\.json`?"), ""),
    (re.compile(r"schema=[\w-]+"), ""),
    (re.compile(r"seed=\d+"), ""),
    (re.compile(r"\bpaifa=\d+"), ""),
    (re.compile(r"(?:排|起)[盘盤]:\s*[^，。；）<\n]*"), ""),
    (re.compile(r"docs/[^\s）)，。<]*\.md"), ""),
    (re.compile(r"`?[\w\u4e00-\u9fa5/\\-]+\.md`?"), ""),
    (re.compile(r"实跑"), "试排"),
    (re.compile(r"<(code|b|i|em|span)>\s*</\1>"), ""),
    # 7) 典籍行号定位（括号里全是行号，读者不需要）
    (re.compile(r"[（(][^）)]*\d[\d\s–—、,，-]*行[^）)]*[）)]"), ""),
    # 6) 删掉编号后只剩空括号的残壳（「四路取用（依 F25）」→「四路取用」）
    (re.compile(r"[（(]\s*[）)]"), ""),
    # 7) 写作者的分群术语（落段/通道）残留在正文里，读者看不懂，整括注去掉
    (re.compile(r"[（(][^）)]*(?:落段|通道)[^）)]*[）)]"), ""),
    (re.compile(r"[（(]\s*(?:依|见|按|据)\s*[）)]"), ""),
    (re.compile(r"--(?:multi|window|seed|time|days)\b(?:\s+\S+)?"), "起盘参数"),
    (re.compile(r"字符画盘图"), "盘图"),
    (re.compile(r"字符画"), "盘图"),
    # 8) 书名后紧跟的原文行号（《烟波钓叟歌句解》197–199）是考据定位，读者不需要
    (re.compile(r"(《[^》]{2,30}》)\s*\d+\s*[–—~—-]\s*\d+"), r"\1"),
    (re.compile(r"(《[^》]{2,30}》)\s*\d{1,4}\s*行"), r"\1"),
    (re.compile(r"(《[^》]{2,30}》)\s*\d{1,4}\s*(?:类|条|页)?(?=\s*[「“（(])"), r"\1"),
    (re.compile(r"(《[^》]{2,30}》)\s*\d{1,4}\s*(?=[\u4e00-\u9fa5]{1,4}[「“])"), r"\1"),
    # 9) 底稿自检残留：bug 编号、gender 代码、任务参数口径、书名后行号
    (re.compile(r"[（(]\s*bug[^）)]*[）)]", re.I), ""),
    (re.compile(r"\bbug\b\s*\d*", re.I), "口径"),
    (re.compile(r"gender\s*参数|gender", re.I), "性别参数"),
    (re.compile(r"任务固定参数"), "起盘输入"),
    (re.compile(r"段[①-⑳]\s*的加权与降级"), "综合加权与降级"),
    (re.compile(r"段[①-⑳]\s*矩阵"), "时间窗矩阵"),
    (re.compile(r"段[①-⑳]\s*逐窗"), "逐窗分析"),
    (re.compile(r"段[①-⑳]\s*的校验项"), "校验项"),
    (re.compile(r"段[①-⑳]\s*里"), "下文"),
    (re.compile(r"段[①-⑳]"), "相关分析"),
    (re.compile(r"本模块"), "本报告"),
    (re.compile(r"\bsha256\b", re.I), "固定指纹"),
    (re.compile(r"[（(]\s*书名\s*[:：]\s*行号\s*[）)]"), ""),
    (re.compile(r"([\u4e00-\u9fa5]{2,12})\s*[:：]\s*\d{2,5}(?=\s*(?:[「“（(）)]|说|判|写|载|言))"), r"\1"),
    (re.compile(r"[（(]\s*(?:见|详见|参见)?\s*\d+(?:\.\d+)+\s*(?:已详|详见)?\s*[）)]"), ""),
    (re.compile(r"(?:，|,)?\s*(?:详见|参见|见)\s*\d+(?:\.\d+)+(?:\s*(?:与|、|和)\s*\d+(?:\.\d+)+)?"), ""),
    (re.compile(r"(《[^》]{2,30}》)\s*\d{1,4}(?=[）)，,。、；;])"), r"\1"),
    # 10) 书名后紧跟的裸行号（黄金策:2415–2416）：正文已有书名，这串定位读者不需要
    (re.compile(r"[（(]\s*[\u4e00-\u9fa5]{2,12}\s*[:：]\s*\d{1,5}(?:\s*[–—~-]\s*\d{1,5})?\s*[）)]"), ""),
    (re.compile(r"(?<=[》」”])\s*\d{1,5}\s*[–—~-]\s*\d{1,5}(?=[，。；、）)])"), ""),
    # 11) 典籍书名后紧跟的「冒号 + 行号」：读者只要书名，不要考据定位。
    #     带书名号的信号最强：《六壬大全》:3881 / 《御定星历考原》:2496-2502 → 只留书名
    (re.compile(r"(《[^》]{2,30}》)\s*[:：]\s*\d{1,5}(?:\s*[–—~/、-]\s*\d{1,5})*"), r"\1"),
    #     裸书名 + ≥3 位行号：苗公:184 / 沈氏玄空学:153 / 原文:144 → 只留书名。
    #     行号≥3 位、且前一词不以「分/值/率」收尾，避免误伤「评分:100」「置信:85」等读数。
    (re.compile(r"([\u4e00-\u9fa5]{2,12})(?<!分)(?<!值)(?<!率)\s*[:：]\s*\d{3,5}(?:\s*[–—~/、-]\s*\d{1,5})*(?![\d%])"), r"\1"),
    #     两位行号但带典籍特征字（经/书/诀/原/鉴/牒/宗/古本/通会/大全/易林/卜易/辨方）
    (re.compile(r"([\u4e00-\u9fa5]{0,10}(?:经|书|诀|原|鉴|牒|宗|古本|通会|大全|易林|卜易|辨方|神鉴|星宗)[\u4e00-\u9fa5]{0,6})\s*[:：]\s*\d{1,5}(?:\s*[–—~/、-]\s*\d{1,5})*(?![\d%])"), r"\1"),
    # 12) 起盘脚本的结构化字段名漏进正文：EVENT_JI_XIONG['婚嫁']['忌'] → 事件宜忌表
    (re.compile(r"[A-Z][A-Z0-9_]{3,}(?:\s*\[[^\]\[]*\])+"), "事件宜忌表"),
    #     单独写出的数组下标片段 `['重吉神']`：去掉脚本下标壳，只留字段名（单引号可能已转成 HTML 实体）
    (re.compile(r"\[\s*(?:'|\"|&#x27;|&#39;|&quot;)([^'\"\[\]&]+)(?:'|\"|&#x27;|&#39;|&quot;)\s*\]"), r"\1"),
    # 13) JSON / Det 叠加残留的口语化
    (re.compile(r"排盘\s*JSON\s*输出"), "排盘结果"),
    (re.compile(r"\bJSON\b"), "盘面数据"),
    (re.compile(r"事实层\s*\+"), "事实层，依"),
    # 14) 内部质检豁免语（FCFV 图存在项……）：改写成读者能懂的说明
    (re.compile(r"属\s*FCFV[^。]*豁免条件"), "（本术不立盘图，故在报告开头另作无盘图声明）"),
    (re.compile(r"\bFCFV\b"), "盘图校验"),
    # 15) 底稿前文已点名典籍、后文用「:行号」指代的裸定位，统一翻成「原文」，别留考据编号
    (re.compile(r"(?<=原文)\s*:\d{3,5}(?:\s*[、，]\s*:\d{3,5})*"), ""),
    (re.compile(r":\d{3,5}\s*与\s*:\d{3,5}"), "原文两处"),
    (re.compile(r":\d{3,5}(?:\s*、\s*:\d{3,5})+"), "原文多处"),
    (re.compile(r"(?<=[按见依据在从据])\s*:\d{3,5}(?:\s*[–—~-]\s*\d{1,5})*"), "原文"),
    (re.compile(r"(?<=[（(「“\s）)])\s*:\d{3,5}(?:\s*[–—~-]\s*\d{1,5})*(?!\d)"), "原文"),
    # 16) 「它和 184 行打架：144 说…，184 说…」这类行号残片，翻成读者能懂的指代
    (re.compile(r"它和\s*\d{3,5}\s*行\s*打架"), "它和原文另一处打架"),
    (re.compile(r"(?<=[：:])\s*\d{3,5}(?=\s*说)"), "一处"),
    (re.compile(r"(?<=，)\s*\d{3,5}(?=\s*说)"), "另一处"),
    # 17) 单元格／片段开头就是「:行号」（典籍名在另一列）：这种位置不可能是时间，收掉裸编号
    (re.compile(r"(?<=>)\s*:\d{1,5}(?:\s*[–—~-]\s*\d{1,5})*"), "原文"),
    (re.compile(r"^\s*:\d{1,5}(?:\s*[–—~-]\s*\d{1,5})*"), "原文"),
    # 18) 出处注脚里的典籍库名标签（【易藏】[道藏] 等）是内部库结构，读者不需要；残留标点一并收
    (re.compile(r"[【\[]\s*(?:易藏|道藏|四库|国学|czhengli)\s*[】\]]"), ""),
    (re.compile(r"原文\s*·\s*。"), "原文"),
    (re.compile(r"·\s*。"), "。"),
    # 19) 起盘命令行参数残留（--pan / --paifa / --seed 等）：统一翻成读者能懂的说法
    (re.compile(r"--[a-zA-Z][\w-]*(?:=[^\s，。；）)]*)?"), "起盘参数"),
]

DISCLAIMER_DEFAULT = ("以上内容属传统术数文化研习，仅供娱乐与文化参考，"
                      "不构成医疗、法律、投资等任何专业决策依据。重大事项请咨询相应专业人士、理性判断。")


def _public(text):
    """对外降噪：把内部标识**就地替换**成可读说法（不删任何一句话），再压掉多余空白。"""
    s = str(text or "")
    for pat, rep in _LEAK_PATTERNS:
        s = pat.sub(rep, s)
    # 删掉编号后常留下「（、、）」「（、）」这类标点残壳：收干净，不留破句
    s = re.sub(r"[、，；,;]{2,}", "、", s)
    s = re.sub(r"[（(][\s、，；,;]*[）)]", "", s)
    s = re.sub(r"([（(])\s*[、，；,;]+", r"\1", s)
    s = re.sub(r"[、，；,;]+\s*([）)])", r"\1", s)
    s = re.sub(r"([（(])[ \t]+", r"\1", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    return s.strip()


def _book_only(ref):
    """把 evidence 的定位压成书名：`火珠林:46` / `《火珠林》:46` → 《火珠林》。"""
    s = _public(ref)
    m = re.match(r"^(.*?)[:：]\s*\d+\s*$", s)
    if m:
        s = m.group(1).strip()
    s = s.strip("《》 ")
    return f"《{s}》" if s else "—"


# 报告必须齐全的段落（缺一段即拒绝出报告；只增不减）
REQUIRED_SECTIONS = ("盘面事实", "原文依据", "应期", "趋吉避凶", "白话解读", "免责")


def _quotes(claims):
    """抽取「原文依据」：每条 evidence 的 quote + 书名。无 quote 时只留书名（诚实标注）。"""
    out, seen = [], set()
    for c in claims or []:
        if not isinstance(c, dict):
            continue
        for ev in c.get("evidence") or []:
            if not isinstance(ev, dict) or ev.get("type") != "classic":
                continue
            book = _book_only(ev.get("ref", ""))
            quote = _public(ev.get("quote", ""))
            key = (book, quote)
            if key in seen:
                continue
            seen.add(key)
            out.append({"book": book, "quote": quote})
    return out


def _evidence_text(evidence):
    """把 claim.evidence 渲染成人话：只给书名 / 规则说明 / 盘面字段名。"""
    out = []
    for ev in evidence or []:
        if not isinstance(ev, dict):
            continue
        typ, ref = ev.get("type"), str(ev.get("ref", ""))
        if typ == "classic":
            out.append(_book_only(ref))
        elif typ == "pan":
            out.append(f"盘面「{_public(ref)}」")
        elif typ == "rule":
            # 规则编号不对外，只留「依据断法规则」这一句
            out.append("断法规则")
    # 去重保序
    seen, uniq = set(), []
    for x in out:
        if x and x not in seen:
            seen.add(x)
            uniq.append(x)
    return "；".join(uniq) if uniq else "—"


def build(payload, pan=None, chain=None, meta=None, diagram=None, include_raw=True):
    """把 payload / 盘面 / 推理链整理成文档模型。payload 不合法时抛 ValueError。

    include_raw=True 时把**未降噪的原始分析**原样收进附录（一字不丢）；
    正文仍是对外可读版。
    """
    if not isinstance(payload, dict):
        raise ValueError("payload 必须是对象（duan-v1）")
    claims = payload.get("claims") or []
    if not isinstance(claims, list) or not claims:
        raise ValueError("payload 缺 claims（至少一条断语）")

    # payload 自带的 meta（占期/问事/综合结论）是底稿派生出来的，必须先落进文档模型，
    # 否则封面 KPI 的「结论」会空成「—」。显式传入的 meta 优先。
    m = dict(payload.get("meta") or {})
    for _k, _v in (meta or {}).items():
        if _v:
            m[_k] = _v
    m.setdefault("方法", payload.get("method") or m.get("方法") or "—")
    m.setdefault("生成时间", _dt.datetime.now().strftime("%Y-%m-%d %H:%M"))

    facts = []
    for f in payload.get("facts") or []:
        if isinstance(f, dict):
            facts.append({"name": _public(f.get("name", "")), "value": _public(f.get("value", ""))})

    segs = []
    if isinstance(chain, dict):
        for s in chain.get("段") or []:
            segs.append({"name": _public(s.get("name", "")), "verdict": s.get("verdict", "中"),
                         "detail": _public(s.get("detail", ""))})
        if chain.get("结论"):
            m.setdefault("综合结论", chain["结论"])

    for s in payload.get("segments") or []:
        if isinstance(s, dict) and s.get("name"):
            segs.append({"name": _public(s.get("name", "")),
                         "verdict": s.get("verdict", "中"),
                         "detail": _public(s.get("detail", ""))})

    cl = []
    for c in claims:
        if not isinstance(c, dict):
            continue
        cl.append({"text": _public(c.get("text", "")),
                   "evidence": _evidence_text(c.get("evidence")),
                   "confidence": c.get("confidence", "中")})

    quotes = _quotes(claims)

    t = payload.get("timing")
    timing = _public(t.get("text", "") if isinstance(t, dict) else (t or "")) or "应期难定"
    note = _public(t.get("note", "")) if isinstance(t, dict) else ""

    a = payload.get("actions") or {}
    b = payload.get("baihua") or {}
    raw = None
    if include_raw:
        raw = {
            "facts": payload.get("facts") or [],
            "claims": payload.get("claims") or [],
            "timing": t if isinstance(t, dict) else {"text": t or ""},
            "actions": a, "baihua": b,
            "matrix": payload.get("matrix") or {},
            "shijia": payload.get("shijia") or [],
            "holding": payload.get("holding") or {},
            "buy": payload.get("buy") or {},
            "limitation": payload.get("limitation", ""),
        }
    return {
        "title": m.get("标题") or f"{m.get('方法', '')}断卦报告",
        "meta": m,
        "facts": facts,
        "quotes": quotes,
        "limitation": _public(payload.get("limitation", "")),
        "segments": segs,
        "claims": cl,
        "timing": timing,
        "timing_note": note,
        "qu": _public(a.get("qu", "")),
        "bi": _public(a.get("bi", "")),
        "step": _public(a.get("step", "")),
        "shuyu": _public(b.get("shuyu", "")),
        "wenshi": _public(b.get("wenshi", "")),
        "conflict": bool(payload.get("conflict")),
        "downgraded": bool(payload.get("downgraded")),
        "diagram": diagram if isinstance(diagram, dict) else None,
        "matrix": _matrix(payload.get("matrix")),
        "shijia": _shijia(payload.get("shijia")),
        "holding": _pair(payload.get("holding"), ("适配", "不宜")),
        "buy": _buy(payload.get("buy")),
        "intro": _intro(payload.get("intro")),
        "highlights": _highlights(payload.get("highlights")),
        "terms": _terms(payload.get("terms")),
        "source_sections": payload.get("source_sections") or [],
        # 新增段（N1–N9）结构化入口：after 指定插在哪一段之后，缺省放末尾
        "extra_sections": [x for x in (payload.get("extra_sections") or [])
                           if isinstance(x, dict) and x.get("title") and x.get("body")],
        "raw": raw,
        "disclaimer": _public(payload.get("disclaimer") or DISCLAIMER_DEFAULT) or DISCLAIMER_DEFAULT,
    }


# ==================== 时间窗矩阵 / 术法分工（投资占验专用扩展） ====================

# 矩阵列：档位 / 方向 / 评级·强度 / 置信 / 关键节点（5 列，窄屏也放得下）
_MATRIX_COLS = ("档位", "方向", "评级·强度", "置信", "关键节点")


def _matrix(m):
    """时间窗矩阵：一档一行。缺 windows 时返回 None（其它术法报告不受影响）。"""
    if not isinstance(m, dict):
        return None
    rows = []
    for w in m.get("windows") or []:
        if not isinstance(w, dict):
            continue
        rows.append({
            "档": _public(w.get("档", "")),
            "方向": _public(w.get("方向", "")),
            "评级": _public(w.get("评级", "")),
            "强度": _public(w.get("强度", "")),
            "置信": _public(w.get("置信", "")),
            "节点": _public(w.get("节点", "")),
            "降级": bool(w.get("降级")),
            "六爻": _public(w.get("六爻", "")),
            "梅花": _public(w.get("梅花", "")),
            "断": _public(w.get("断", "")),
            "白话": _public(w.get("白话", "")),
            "术断": [{"术": _public(x.get("术", "")), "方向": _public(x.get("方向", "")),
                      "依据": _public(x.get("依据", ""))}
                     for x in (w.get("术断") or []) if isinstance(x, dict)],
            "风险": [{"信号": _public(x.get("信号", "")), "级别": _public(x.get("级别", "")),
                      "说明": _public(x.get("说明", ""))}
                     for x in (w.get("风险") or []) if isinstance(x, dict)],
            "数据": _public(w.get("数据", "")),
        })
    if not rows:
        return None
    return {"note": _public(m.get("note", "")), "rows": rows}


def _shijia(sj):
    """时家四术：术 / 立盘 / 负责档 / 方向 / 断。"""
    out = []
    for x in sj or []:
        if not isinstance(x, dict):
            continue
        out.append({"术": _public(x.get("术", "")), "盘": _public(x.get("盘", "")),
                    "覆盖": _public(x.get("覆盖", "")), "方向": _public(x.get("方向", "")),
                    "断": _public(x.get("断", "")), "角色": _public(x.get("角色", ""))})
    return out


def _pair(d, keys):
    if not isinstance(d, dict):
        return None
    out = {k: _public(d.get(k, "")) for k in keys}
    return out if any(out.values()) else None


def _buy(d):
    if not isinstance(d, dict):
        return None
    can = [_public(x) for x in (d.get("能回答") or []) if str(x).strip()]
    cannot = _public(d.get("不能回答", ""))
    return {"能回答": can, "不能回答": cannot} if (can or cannot) else None


def _intro(d):
    """「投资占卜（白话版）」章节：先讲清术法逻辑，再让人看数据。"""
    if not isinstance(d, dict) or not (d.get("lead") or d.get("blocks")):
        return None
    return {
        "lead": _public(d.get("lead", "")),
        "blocks": [{"h": _public(b.get("h", "")), "p": _public(b.get("p", ""))}
                   for b in (d.get("blocks") or []) if isinstance(b, dict)],
        "table": [{"术": _public(x.get("术", "")), "白话": _public(x.get("白话", "")),
                   "档": _public(x.get("档", ""))}
                  for x in (d.get("table") or []) if isinstance(x, dict)],
        "howto": [_public(x) for x in (d.get("howto") or []) if str(x).strip()],
    }


def _highlights(lst):
    """「三句话看懂」：给不想读长文的人一个入口，但不能代替正文。"""
    out = [_public(x) for x in (lst or []) if str(x).strip()]
    return out[:5] or None


def _terms(lst):
    """术语小抄：术语 → 白话 → 盘上取值。只解释本盘真出现的术语。"""
    out = []
    for x in lst or []:
        if not isinstance(x, dict):
            continue
        t = {"词": _public(x.get("词", "")), "义": _public(x.get("义", "")),
             "盘": _public(x.get("盘", ""))}
        if t["词"] and t["义"]:
            out.append(t)
    return out or None


def _source_title(sec):
    return {"facts": "盘面事实", "summary": "一眼摘要", "timing": "应期",
            "actions": "趋吉避凶", "quotes": "原文依据", "baihua": "白话解读"}.get(
                sec.get("role"), sec.get("title") or "专题分析")


def _report_label(value):
    return re.sub(r"^[\s◈◆◇⚡⚠🔬💡🧭🎨💼🔢🎁🍵]+", "", _public(value)).rstrip("：:")


# 标题里只对写作者有意义的括号说明（宽度/列数/字段编号/写作要求）不对外
_HEAD_NOISE_RE = re.compile(
    r"[（(][^）)]*(?:宽\s*[≤<]?|八列|七列|八\s*列|F\d{2}|脚本|必须|不许|须|省略|臆补"
    r"|逐条|逐项|≥|≤|强制|逐句|逐支)[^）)]*[）)]")

# 子标题（h3）额外剥离：字段枚举、校验口径、英文内部术语
_SUB_NOISE_RE = re.compile(
    r"[（(][^）)]*(?:／|/|Det|Sto|Und|claim|evidence|confidence|逐句|逐支|照抄"
    r"|可复核|对得上|出处指针|层次)[^）)]*[）)]")

_CIRCLED_RE = re.compile(r"^[\s①-⑳㉑-㉟❶-➓]+")
_NUM_PREFIX_RE = re.compile(r"^(\d+(?:\.\d+)*)\s*[、.]?\s*")


def _head_text(s, sub=False):
    """章节/子标题的对外文本：去掉写作约束括号，再走全局降噪。"""
    t = str(s or "")
    if sub:
        t = _SUB_NOISE_RE.sub("", t)
    t = _public(_HEAD_NOISE_RE.sub("", t)).strip()
    # 「九宫字符画」这类底稿用语，对读者就是「盘图」
    t = re.sub(r"[（(]\s*(?:九宫|七宫)?字符画\s*[）)]", "", t)
    t = re.sub(r"[九七]?宫?字符画|字符图", "盘图", t)
    # 标题后半截常是写作指令（「每句＝结论＋依据半句」「逐号落实」），不是标题
    m = re.match(r"^(.{2,}?)\s+(?:每|逐|只|仅|须|按|依|全部|一律|决定级|不许).{0,32}$", t)
    # 「（日干宫 vs 时干宫 vs 用神宫）」里的“用”不是写作指令；括号未闭合前不截。
    if m and not re.search(r"[（(][^）)]*$", m.group(1)):
        return m.group(1).rstrip(" ，,、")
    return t


def _split_head(title):
    """H2 标题 → (主标题, 副标题)：剥掉圈号，末尾括号或「＋」后的并列项降为副标。"""
    t = _CIRCLED_RE.sub("", _head_text(title)).strip()
    m = re.match(r"^(.+?)[（(]([^）)]{2,})[）)]\s*$", t)
    if m and m.group(1).strip():
        main, sub = m.group(1).strip(), m.group(2).strip()
    else:
        main, sub = t or "—", ""
    # 「大环境 月令旺衰 ＋ 反吟 ＋ 内外盘」：主标只留头一个词，其余降副标
    if not sub:
        m = re.match(r"^(.{2,6}?)\s+([＋+·]?\s*\S.{5,})$", main)
        if m:
            main = m.group(1).strip()
            sub = re.sub(r"^[＋+·]\s*", "", m.group(2).strip())
    # 「综合判断 ＋ 七级评级 ＋ 确定性标注」：主标只留第一段，其余并进副标
    parts = [x for x in re.split(r"\s*[＋+]\s*", main) if x.strip()]
    if len(parts) > 1 and len(parts[0]) >= 2:
        tail = " · ".join(parts[1:])
        main = parts[0].strip()
        sub = f"{tail}　{sub}" if sub else tail
    if sub:
        sub = re.sub(r"\s*[＋+]\s*", " · ", sub)
    # 副标里若是「怎么写这一节」的写作约定（五件套/每层/逐条/全量过），读者不需要
    if sub and re.search(r"件套|层分开|全量过|只把|每句|每层|逐条|三类都点|写成|必须|不许|不写", sub):
        sub = ""
    # 副标里与主标同义的项（风险边界／本盘边界／免责）只是重复，剔掉
    if sub:
        kept = [x.strip() for x in re.split(r"\s*·\s*", sub)
                if x.strip() and not re.fullmatch(r"(?:本盘|风险)?边界|免责声明?|limitation", x.strip())]
        sub = " · ".join(kept)
    return main or "—", sub


def _head_plain(title):
    """同上，供 Markdown 侧使用（保留副标文字，不丢内容）。"""
    main, sub = _split_head(title)
    return f"{main}（{sub}）" if sub else main


def _h2(title):
    main, sub = _split_head(title)
    if not sub:
        return f"<h2>{_e(main)}</h2>"
    return f'<h2>{_e(main)}<span class="h2-sub">{_e(sub)}</span></h2>'


def _h3(text, md=False, level=3):
    """H3 子标题：把「1.2」做成序号块，括号说明降为副标；四级标题降为小标。"""
    if not md:
        return f'<h3 class="source-sub">{_e(_report_label(text))}</h3>'
    t = _head_text(text, sub=True)
    if level >= 4:
        return f'<h4 class="source-sub2">{_public(t)}</h4>'
    m = _NUM_PREFIX_RE.match(t)
    num = m.group(1) if (m and m.end() < len(t)) else ""
    body = _public(t[m.end():]) if num else t
    mm = re.match(r"^(.+?)[（(]([^）)]{2,})[）)]\s*$", body)
    main, sub = (mm.group(1).strip(), mm.group(2).strip()) if mm else (body, "")
    if num:
        head = f'<span class="h3-n">{_e(num)}</span><span class="h3-t">{main}</span>'
        if sub:
            head += f'<span class="h3-s">{sub}</span>'
        return f'<h3 class="source-sub">{head}</h3>'
    if sub:
        return (f'<h3 class="source-sub"><span class="h3-t">{main}</span>'
                f'<span class="h3-s">{sub}</span></h3>')
    return f'<h3 class="source-sub">{t}</h3>'


def _kpi_text(s, limit=36):
    """KPI「结论」：只放一句能独立读懂的短结论，细节留给正文与末尾「结论总结」。"""
    t = _html.unescape(str(s or ""))
    t = re.sub(r"\s+", " ", _public(re.sub(r"\*\*|</?b>", "", t))).strip()
    # 「一句话定性（依 F25 的问事范围——……）：」这类标签壳先剥掉，只留结论本体
    t = re.sub(r"^(?:一句话给行动|一句话定性|一句话结论|一句话|定性|结论|总断)\s*"
               r"[（(][^）)]*[）)]\s*[：:，,]?\s*", "", t)
    t = re.sub(r"^(?:一句话给行动|一句话定性|一句话结论|一句话|定性|结论|总断)[：:]\s*", "", t)
    if not t or t in ("—", "-", "无"):
        return "—"
    if len(t) <= limit:
        return t
    cut = max(t.rfind(p, 0, limit) for p in "。！？")
    if cut >= 12:
        return t[:cut + 1]
    cut2 = max(t.rfind(p, 0, limit) for p in "，、；：")
    if cut2 >= 12:
        return t[:cut2] + "……"
    return t[:limit] + "……"


def _verdict_full(s, max_len=240):
    """末尾「结论总结」用：结论说完整，但最多两句，不把整段摘要搬过来。"""
    t = _html.unescape(str(s or ""))
    t = re.sub(r"\s+", " ", _public(re.sub(r"\*\*|</?b>", "", t))).strip()
    t = re.sub(r"^(?:一句话给行动|一句话定性|一句话结论|一句话|定性|结论|总断)\s*"
               r"[（(][^）)]*[）)]\s*[：:，,]?\s*", "", t)
    t = re.sub(r"^(?:一句话给行动|一句话定性|一句话结论|一句话|定性|结论|总断)[：:]\s*", "", t)
    if not t or t in ("—", "-", "无"):
        return ""
    parts = [p for p in re.split(r"(?<=[。！？])", t) if p.strip()]
    if len(parts) >= 2:
        t = "".join(parts[:2]).strip()
    if len(t) > max_len:
        cut = max(t.rfind(p, 0, max_len) for p in "。！？；，")
        t = (t[:cut + 1] if cut >= 40 else t[:max_len] + "……")
    return t


def _plain_parts(doc):
    """从底稿里捡出结论总结要用的白话素材：白话、落到你、结论、避凶、应期窗口、一小步。"""
    parts = {"bai": [], "fall": [], "step": "", "concl": [], "avoid": [], "timing": []}
    in_plain = step_next = want_avoid = want_timing = False
    for sec in doc.get("source_sections") or []:
        for b in sec.get("blocks") or []:
            typ = b.get("type")
            if typ == "subheading":
                title = _public(b.get("text") or "")
                in_plain = "白话" in title
                step_next = bool(re.search(r"今日可行|一小步", title))
                want_avoid = "避凶" in title
                want_timing = re.search(r"应期|时间窗口", title) is not None
                continue
            if typ == "list":
                items = [_digest_plain(x) for x in b.get("items") or []]
                # 「今天做三件事：」后面紧跟的清单，接在 step 里，别让总结断在冒号上
                if parts["step"] and parts["step"].rstrip().endswith(("：", ":")):
                    tail = "；".join(x.strip(" 　") for x in items if x.strip())
                    if tail:
                        head = parts["step"].rstrip()
                        if not head.endswith(("：", ":", "，", ",")):
                            head += "："
                        parts["step"] = head + " " + tail
                    continue
                if want_avoid:
                    for x in items[:3]:
                        if len(x) > 8:
                            parts["avoid"].append(x)
                    want_avoid = False
                    continue
                # 五件套式清单：**结论**／**落到你身上**／**白话** 逐条收进素材池
                for x in items:
                    label, body = _digest_label(x)
                    if not label or len(body) < 14:
                        continue
                    if re.search(r"结论|判词|定性", label):
                        parts["concl"].append(body.strip())
                    elif re.search(r"落到你|套到|用在你身上", label):
                        parts["fall"].append(body.strip())
                    elif re.search(r"白话|说白了|说人话", label):
                        parts["bai"].append(body.strip())
                continue
            if typ == "matrix":
                if want_timing:
                    rows = b.get("rows") or []
                    head = [_digest_plain(x) for x in (rows[0] if b.get("header") else [])]
                    # 只有真正按「日期/时间」立表的才当应期窗口；其余表格不是时间表
                    if not any(re.search(r"日期|时间|应期|窗口|节点", h) for h in head):
                        want_timing = False
                        continue
                    body = rows[1:] if b.get("header") else rows
                    di = next((i for i, h in enumerate(head) if "日期" in h), 0)
                    oi = next((i for i, h in enumerate(head) if "观察" in h), len(head) - 1)
                    for r in body[:3]:
                        d = _digest_plain(r[di]) if di < len(r) else ""
                        o = _digest_plain(r[oi]) if oi < len(r) else ""
                        if d and o:
                            o = re.sub(r"^[^：:]{0,12}[：:]\s*", "", o).strip() or o
                            parts["timing"].append(f"{d}：{o}")
                want_timing = False
                continue
            if typ == "paragraph":
                raw = _digest_plain(b.get("text") or "")
                if step_next and raw:
                    parts["step"] = raw.strip()
                    step_next = False
                    continue
                label, body = _digest_label(raw)
                if re.search(r"结论|判词|定性", label) and len(body) > 10 \
                        and len(parts["concl"]) < 8:
                    parts["concl"].append(body.strip())
                    continue
                if re.search(r"落到你|套到|用在你身上", label) and len(body) > 16:
                    parts["fall"].append(body.strip())
                    continue
                if in_plain and len(raw) > 12:
                    parts["fall"].append(re.sub(r"^(?:说人话|说白了)\s*[—–-]+\s*", "", raw).strip())
                    continue
                m = re.search(r"(?:说人话|说白了)\s*[—–-]+\s*(.+)$", raw, re.S)
                if m and len(m.group(1)) > 12:
                    parts["fall"].append(m.group(1).strip())
            elif typ == "verdict_card":
                for it in b.get("items") or []:
                    label, body = _digest_label(_digest_plain(it))
                    if re.search(r"结论|判词|定性", label):
                        if len(body) > 10 and len(parts["concl"]) < 4:
                            parts["concl"].append(body.strip())
                    elif re.search(r"落到你|套到", label) and len(body) > 12:
                        parts["fall"].append(body.strip())
                    elif re.search(r"白话|说白了", label) and len(body) > 12:
                        parts["bai"].append(body.strip())
    return parts


_LIUYAO_WORDS = (
    ("静卦的盘面语言是", "说白了就是"), ("静卦的盘面语言", "说白了就是"),
    ("旬空而假空", "暂时空着、但其实补得上"),
    ("六冲主散", "这种卦最怕的就是事情散掉"),
    ("「财」坐在你自己身上", "钱就挂在你名下"),
    ("临玄武，玄武主暗昧、盗骗、私情", "暗处有说不清的手脚"),
    ("合住应位之财", "资金那头对上了"), ("衰待旺", "钱慢慢回劲"),
    ("动待合", "暗处的扣减被合住"), ("暗切", "暗处扣减"),
    ("劫财当值", "同业争利当值"), ("来分你钱的那股力位", "那个分钱的位置"),
    ("暗处在来分你钱的那股力位", "暗处那个分钱的位置"),
    ("暗动能克", "暗里能动、但克力有限"), ("冲克", "冲住"), ("克力打折", "力量打折"),
    ("有而不畅", "钱有、但流得不顺"), ("衰而不破", "力量弱、但根没断"),
    ("玄武", "暗处"), ("腾蛇", "缠绕"), ("青龙", "喜事"), ("白虎", "急事"),
    ("勾陈", "拖延"), ("朱雀", "口舌"),
    ("财持世", "钱在你名下"), ("妻财", "这笔钱"), ("用神", "你问的这件事"),
    ("原神", "支撑它的来路"), ("忌神", "来分你钱的那股力"),
    ("世爻", "你这一方"), ("应爻", "对方"), ("旬空", "暂时落空"),
    ("月令", "这个月的力量"), ("月建", "这个月的力量"), ("月破", "这个月最弱"),
    ("日辰", "今天"), ("日建", "今天"), ("动爻", "会变动的那一处"),
    ("本卦", "这个卦"), ("变卦", "结果"), ("静卦", "六个爻都不动"),
    ("六冲卦主散", "这种卦最怕的就是事情散掉"), ("六冲卦", "这种卦"),
    ("六冲", "六冲卦"), ("假空", "看着空、其实补得上"),
    ("卦里六爻一个都不动", "这件事现在一点没动"), ("六爻一个都不动", "一点没动"),
    ("六个爻都不动", "整件事一动没动"), ("六个爻", "整件事"),
    ("盘面语言是", "说白了就是"), ("盘面语言", "说白了"),
    ("从盘面看", "说白了"), ("盘面", ""), ("卦里", ""),
    ("「财」", "「钱」"), ("两支相冲", "两边对不上"),
    ("父母", "凭证"), ("官鬼", "压力与风险"), ("兄弟", "同业"),
    ("财衰", "钱的力量偏弱"), ("财旺", "钱的力量足"),
    ("旺相", "力量足"), ("休囚", "没劲"),
    ("子水", ""), ("辰土", ""), ("戌土", ""), ("寅木", ""), ("卯木", ""),
    ("申金", ""), ("酉金", ""), ("亥水", ""), ("巳火", ""), ("午火", ""),
    ("丑土", ""), ("未土", ""),
    # 「忌神」已换成「来分你钱的那股力」，后面再跟「位」就变成病句，收一下
    ("来分你钱的那股力位", "那个分钱的位置"),
)

# 各术结论总结里的术语 → 日常说法（只作用于结尾这段白话，不改正文断语）
_METHOD_WORDS = {
    "梅花": (("用克体", "事压着你"), ("体克用", "你能压住事"), ("用生体", "事来帮你"),
             ("体生用", "你一直往外贴力气"), ("比和", "两边合得上"),
             ("互卦", "过程"), ("变卦", "结果"), ("体卦", "你这一方"), ("用卦", "对方")),
    "奇门": (("值符", "主事的那一方"), ("日干", "你这一方"), ("时干", "这件事"),
             ("生门得九天", "生门又得高处之力"), ("生门", "生路"), ("死门", "死路"),
             ("反吟", "反复"), ("伏吟", "原地打转"), ("空亡", "落空"), ("九星", "那几颗星")),
    "大六壬": (("初传", "开头"), ("中传", "中间"), ("末传", "结尾"),
              ("入墓", "使不上劲"), ("天空", "落空"), ("八专", "这种课式"), ("空亡", "落空")),
    "八字": (("用神土不透干", "那点能帮你的土气没露出来"), ("印星", "底牌（学历、证书、名声）"),
             ("庚金", "你这副金命"), ("用神", "对你最有用的一股力"), ("透干", "摆到明面上"),
             ("自刑", "自己跟自己较劲"), ("七杀", "压力"), ("正官", "规矩"), ("偏财", "外快")),
    "合婚": (("自刑", "自己跟自己较劲"), ("属相", "生肖")),
    "紫微": (("紫微天相这一组", "这一组星"), ("这一步大限", "这一步运"), ("铃星", "一股急火"),
             ("紫微天相", "这一组星"), ("廉贞庙", "旺位"), ("（四辅）", ""),
             ("（科忌同宫）", ""), ("官禄", "工作"), ("子女宫", "子女与作品"),
             ("父母宫", "父母与文书"),
             ("空宫", "那一格空着"), ("借对宫", "借对面的宫位"),
             ("大限", "这十年"), ("流年", "今年")),
    "七政": (("木星庙当限", "木星旺的十年"), ("木星庙", "木星旺的十年"),
             ("田宅空宫", "家宅这一格空着"),
             ("男女宫", "子女与作品那一格"), ("金木相刑", "金木相克"),
             ("命宫无星", "命宫没有主星")),
    "金口诀": (("上面有人卡（官动）", "上面有人卡"), ("贵神", "对方的态度"),
              ("用爻", "事情本身"), ("四位", "四个方面"), ("这一课", "这一盘"),
              ("本课", "这一盘"), ("方克将·钱财散失", "「方克将」（钱容易散）"),
              ("吉神", "好的信号"), ("凶神", "坏的信号"),
              ("空亡", "落空"), ("官动", "上面有人卡"), ("贼动", "里面有人分"),
              ("鬼动", "话说坏了")),
    "射覆": (("天将临辰未给", "天将那一层也没给出区分"),),
    "风水": (("游年四吉四凶", "按你的命卦排出的四方吉、四方凶"),
             ("五黄压延年", "最凶的煞星压住寿和之位"), ("二黑叠六煞", "病符星叠在煞位"),
             ("八白左辅星", "当旺的财星"), ("九紫右弼星", "喜庆星"),
             ("五黄", "最凶的煞星"), ("二黑", "病符星"),
             ("八白", "当旺的财星"), ("九紫", "喜庆星"),
             ("延年", "寿和之位"), ("六煞", "煞位"), ("绝命", "尽绝之位"),
             ("东四宅", "东边这一路的宅子"), ("坎命", "坎水命"),
             ("坎宅", "坐北朝南的宅子"), ("游年", "按命卦排的方位")),
    "太乙神数": (("五将不发", "现在还不是动手的时候"), ("掩格", "赢了外面、掏了里面"),
                 ("主客算", "主客对比"), ("主方", "后手一方"), ("客方", "先手一方"),
                 ("始击", "开局的那股势")),
    "天文占": (("荧惑守张", "火星停在张宿"), ("金星陷角", "金星落在角宿、位置失当"),
               ("金星陷", "金星失位"), ("火水相刑", "火星水星相克"),
               ("火金六合", "火星金星相合"), ("土水拱照", "土星水星互拱"),
               ("荧惑", "火星"), ("辰星", "水星"), ("太白", "金星"),
               ("岁星", "木星"), ("镇星", "土星"),
               ("拱照", "拱着帮"), ("相刑", "相克"), ("六合", "相合")),
    "其他": (("世应比和", "你和对方气场合得上"), ("枯瓠", "空心的老葫芦"),
             ("震之震", "这一卦"), ("之卦", "变出来的那一卦")),
    "失物寻人": (("财爻", "代表失物的那一项"), ("持世", "在你这一方"), ("衰", "力量偏弱")),
    "相术": (("神藏", "藏得住神"), ("上停", "额头这一段"),
             ("中停", "鼻梁这一段"), ("下停", "下巴这一段")),
}


def _summary_words(text, method=""):
    """结论总结里只留人话：括号里的术语注脚去掉，六爻的术语换成日常说法。"""
    s = str(text or "")
    s = re.sub(r"[（(][^）)]{0,20}(?:用神|原神|忌神|世爻|应爻|旬空|月破|日辰|六冲|动爻|财持世)"
               r"[^）)]{0,20}[）)]", "", s)
    if "六爻" in (method or ""):
        for a, b in _LIUYAO_WORDS:
            s = s.replace(a, b)
    for key, words in _METHOD_WORDS.items():
        if key in (method or ""):
            for a, b in words:
                s = s.replace(a, b)
    # 底稿里的书名:行号定位，读者不需要（别误伤「12-21」这类日期）
    s = re.sub(r"综合\s*\d+(?:\.\d+)?\s*/\s*100[，、。]?", "", s)
    s = re.sub(r"(?:七级)?评级\s*[「“\"][^」”\"]*[」”\"]", "", s)
    s = re.sub(r"[\u4e00-\u9fa5]{2,6}\s*[:：]\s*\d{2,4}(?![\d\-–/])", "", s)
    # 「T+3」「1+2」里的加号是编号，不是并列；只有真正连接词句的加号才改成逗号
    s = re.sub(r"(?<![A-Za-z0-9])\+", "，", s)
    s = s.replace("＋", "，")
    s = re.sub(r"[ \t]*，[ \t]*", "，", s)
    s = re.sub(r"[、，]?；[、，]?", "；", s)
    s = s.replace("。；", "；").replace("；。", "；")
    s = re.sub(r"([\u4e00-\u9fa5A-Za-z0-9]{2,12})（\1）", r"\1", s)
    s = re.sub(r"[（(]\s*[）)]", "", s)
    s = re.sub(r"[，、]{2,}", "，", s)
    s = re.sub(r"。{2,}", "。", s)
    s = s.replace("。，", "。")
    s = re.sub(r"\s{2,}", " ", s).strip()
    # 删掉编号/书行定位后常留下「、：」「，：」这类标点残头，收干净
    return s.lstrip("、，：:；; 　")


def _narrative(parts, digest, meta):
    """结论总结：你问的 / 一句话 / 整件事怎么走到现在 / 关键几处 / 时间点 / 落到你身上 / 先别做 / 现在能做。

    底稿信息足时如实铺开（每组 3–4 条）；信息少的盘用「接下来怎么做」「时间上怎么把握」
    「再说明白一点」补上，让每份都读得出一件事的来龙去脉，而不是只留一个结论壳。
    """
    method = meta.get("方法") or ""
    out = []

    def total():
        n = 0
        for _, v in out:
            n += len(v) if isinstance(v, str) else sum(len(x) for x in v)
        return n

    ask = _public(meta.get("问事") or "").strip(" ：:，,。")
    if ask:
        out.append(("你问的", ask))
    plain = _full_plain(digest.get("plain") or "", max_len=560)
    head, _ = _first_sentence(plain) if plain else ("", "")
    one = _kpi_text(digest.get("cover") or meta.get("综合结论") or "", limit=120) or head
    if one:
        out.append(("一句话", one))
    seen = one
    # 整段白话展开：这是「厚」的主体，把话说完，不截成两句
    story = plain
    if not story:
        story = _full_plain(digest.get("lead") or "", max_len=560)
    if story and one and story[:12] == one[:12]:
        story = story[len(one):].lstrip("。；，：、 ")
    if story and len(story) > 30:
        out.append(("整件事怎么走到现在", story))
        seen += story
    # 底稿分步断下的几条结论，挑不重复的，当「关键几处」；整体薄就多给一条
    picks = []
    pick_limit = 4 if total() < 950 else 3
    raw_picks = list(parts.get("concl") or []) + [p.get("text") or "" for p in digest.get("points") or []]
    for x in raw_picks:
        t = _full_plain(x, max_len=190)
        if len(t) < 14 or t[:14] in seen:
            continue
        # 只讲「未接行情／不作依据」这类口径说明，不是断事结论，别当要点
        if re.search(r"未接行情|交叉验证|本报告|这份报告|不作方向依据|只作参考", t):
            continue
        if one and one[-20:] in t:
            continue
        bare_t = re.sub(r"[\s，。；：、「」“”（）()]", "", t)
        bare_one = re.sub(r"[\s，。；：、「」“”（）()]", "", one or "")
        if bare_t and bare_t[:12] in bare_one:
            continue
        picks.append(t)
        seen += t
        if len(picks) >= pick_limit:
            break
    if picks:
        out.append(("再往下看，关键在这几处", picks))
    # 应期：优先底稿的应期窗口清单，没有再退到底稿摘出的应期判断
    timing = [x for x in parts.get("timing") or [] if len(x) > 6][:4]
    if not timing:
        dt = _full_plain(digest.get("timing") or "", max_len=220)
        if len(dt) > 15 and dt[:14] not in seen:
            timing = [dt]
            seen += dt
    if timing:
        out.append(("时间上的观察点", timing))
    # 落到你身上：短的盘放宽到四条，把话讲透；多条并成一栏列表，别重复同一行标题。
    # 同一份底稿里既有白话版、也有术语版时，优先留说人话的那几条。
    fall_raw = []
    for x in parts.get("fall") or []:
        t = _full_plain(x, max_len=320)
        if len(t) < 16 or t[:14] in seen:
            continue
        fall_raw.append(t)
    fall_limit = 4 if total() < 1000 else 3
    if fall_raw:
        def _fall_score(t):
            s = 3 * len(re.findall(r"白话|说白了|你的处境|落到你", t)) + t.count("你")
            s -= 2 * len(re.findall(r"用神|世爻|应爻|旬空|月破|旺相|休囚|三传|四课|课体|黄经|纳甲", t))
            return s
        keep = sorted(sorted(range(len(fall_raw)),
                             key=lambda i: (-_fall_score(fall_raw[i]), i))[:fall_limit])
        falls = [fall_raw[i] for i in keep]
        for t in falls:
            seen += t
        out.append(("落到你身上", falls[0] if len(falls) == 1 else falls))
    avoid = [x for x in parts.get("avoid") or [] if len(_digest_plain(x)) > 8][:3]
    if avoid:
        out.append(("这几件事先别做", avoid))
    st = parts.get("step") or ""
    if st:
        out.append(("现在就能做", _full_plain(st, max_len=260)))
    elif digest.get("action"):
        act = _full_plain(digest["action"], max_len=260)
        if len(act) > 15 and act[:14] not in seen:
            out.append(("接下来怎么做", act))
            seen += act
    # 仍然偏薄：把底稿里另外几段白话补上来，宁可多给一句，不留空壳
    if total() < 1000:
        for x in parts.get("bai") or []:
            t = _full_plain(x, max_len=300)
            if len(t) < 20 or t[:14] in seen:
                continue
            out.append(("再说明白一点", t))
            seen += t
            if total() >= 1000:
                break
    if total() < 800 and digest.get("boundary"):
        bd = _full_plain(digest["boundary"], max_len=240)
        if len(bd) > 15 and bd[:14] not in seen:
            out.append(("这份盘管不到的地方", bd))
            seen += bd
    cleaned = []
    for h, v in out:
        if h == "你问的":
            # 问事是用户原话，只做去噪，不翻成白话，免得把问题本身改掉
            cleaned.append((h, v))
            continue
        if isinstance(v, list):
            cleaned.append((h, [_summary_words(x, method) for x in v]))
        else:
            cleaned.append((h, _summary_words(v, method)))
    return cleaned


def _full_plain(text, max_len=420):
    """白话总结整段照收（不截成两句），只在超长时按句号收口。"""
    t = re.sub(r"</?(?:b|i|code|a|strong|em)\b[^>]*>", "", str(text or ""))
    t = _html.unescape(t).replace("**", "").replace("__", "").replace("`", "")
    t = re.sub(r"\s+", " ", _public(t)).strip()
    t = re.sub(r"^(?:说人话|一句话白话)[——:：\s]*", "", t)
    # 底稿偶有一句在段首重复一遍（标题句 + 正文句），去掉后半段重复，别在结尾连着说两遍
    probe = t[:16]
    if len(probe) >= 8:
        k = t.find(probe, 8)
        if 0 < k < len(t) - 10:
            t = t[:k].strip(" ，,；;、")
    if len(t) <= max_len:
        return t
    cut = max(t.rfind(p, 0, max_len) for p in "。！？；")
    return t[:cut + 1] if cut >= 40 else t[:max_len].rstrip("，、；") + "。"


def _first_sentence(text):
    """把一段白话拆成「主句 + 余下」。主句太短（<12 字）就并到下一句，不硬断。"""
    t = str(text or "").strip()
    if not t:
        return "", ""
    parts = re.split(r"(?<=[。！？])", t)
    head = parts[0].strip()
    i = 1
    while len(head) < 12 and i < len(parts):
        head += parts[i].strip()
        i += 1
    rest = "".join(parts[i:]).strip()
    return head, rest


# ==================== 全文研读摘要 ====================
# 封面与结尾不再共用 `meta["综合结论"]` 一个来源。这里遍历所有正文段、列表与结论表，
# 分别抽取白话主句、各专题结论、时间和行动；只重组底稿已有判断，不新造断语。
def _digest_plain(value):
    t = re.sub(r"</?(?:b|i|code|a|strong|em)\b[^>]*>", "", str(value or ""))
    t = _html.unescape(t).replace("**", "").replace("__", "").replace("`", "")
    t = re.sub(r"\s+", " ", _public(t)).strip()
    t = re.sub(r"与\s*[①-⑳]\s*的\s*\d+(?:\.\d+)?\s*分互相印证[。]?", "", t)
    t = re.sub(r"(?<=[\u4e00-\u9fa5])\s+(?=[\u4e00-\u9fa5])", "", t)
    t = re.sub(r"(?:，|,)?\s*依\s*的[^，。；：:]*", "", t)
    t = re.sub(r"(?:，|,)\s*的[^，。；：:]*", "", t)
    t = re.sub(r"依\s+(?=的|所|其)", "", t)
    return re.sub(r"^[\s、，,：:；;]+", "", t).strip()


def _digest_clip(value, limit=130):
    t = _digest_plain(value)
    t = re.sub(r"^(?:一句话给行动|一句话定性|一句话结论|一句话节奏|一句话|问事解读|"
               r"综合判断|定性|结论|总断|白话|落到你(?:身上)?|做什么|具体做法)\s*"
               r"(?:[（(][^）)]*[）)])?\s*[：:]\s*", "", t)
    t = re.sub(r"^说人话\s*[—–-]+\s*", "", t).strip(" ：:，,、；")
    if len(t) <= limit:
        return t
    cut = max(t.rfind(p, 0, limit) for p in "。！？；")
    if cut >= 28:
        return t[:cut + 1]
    cut = max(t.rfind(p, 0, limit) for p in "，、")
    return (t[:cut] if cut >= 28 else t[:limit]).rstrip("，、；") + "……"


def _digest_cover(value, limit=58):
    """封面只留一个完整判断；优先结论分句，不把证据清单截成半句话。"""
    t = _digest_clip(value, 240)
    rating = ""
    m = re.match(r"^(中偏上|上上|上吉|中上|中平|中下|下平|下下)\s*[（(][^）)]*\d+\s*/\s*100[^）)]*[）)]\s*[—–-]*\s*", t)
    if m:
        rating, t = m.group(1), t[m.end():]
    t = re.sub(r"综合\s*\d+(?:\.\d+)?\s*/\s*100[，,]?\s*", "", t)
    t = re.sub(r"七级评级\s*[「“][^」”]+[」”][。]?", "", t).strip(" ：:，,、；")
    sentences = [x.strip() for x in re.split(r"(?<=[。！？])", t) if x.strip()]
    if sentences:
        t = sentences[0]
        if len(t) < 12:
            extra = next((x for x in sentences[1:]
                          if re.search(r"格局|结论|宜|不是", x) and len(t + x) <= limit), "")
            t += extra
        elif len(sentences) > 1 and re.match(r"(?:但|但是|可是|然而)", sentences[1]) \
                and len(sentences[1]) <= limit:
            t = sentences[1]
    if len(t) <= limit:
        return t
    if t.startswith("这是一件") and "；" in t:
        first_part = t.split("；", 1)[0].strip()
        if len(first_part) <= 70:
            return first_part.rstrip("。") + "。"

    # 多个短专题并列时，保留前两个判断本身，舍弃破折号后的证据。
    parts = [x.strip(" ：:，,、；") for x in t.split("；") if x.strip()]
    short_parts = [x.split("——", 1)[0].strip(" ：:，,、；") for x in parts]
    if len(short_parts) >= 3 and all(6 <= len(x) <= 50 for x in short_parts[:2]):
        picked = []
        for x in short_parts:
            candidate = "；".join(picked + [x])
            if len(candidate) > limit:
                break
            picked.append(x)
        if picked:
            return "；".join(picked).rstrip("。") + "。"

    if "——" in t:
        head, rest = t.split("——", 1)
        last = rest.split("，")[-1].strip(" ：:，,、；")
        combined = f"{head.strip()}：{last}"
        if len(head.strip()) <= 26 and re.match(r"须|宜|不宜|眼下|所以|能|是|判", last) \
                and len(combined) <= limit:
            return combined
    colon = re.split(r"[：:]", t, maxsplit=1)[0].strip()
    if 12 <= len(colon) <= limit and not re.search(r"(?:盘|如下|包括|三件事|窗口|未来\s*1\s*周)$", colon):
        return colon.rstrip("，,；;") + "。"
    tail = re.split(r"——", t)[-1].strip(" ：:，,、；")
    if 10 <= len(tail) <= limit:
        return (f"整体{rating}：" if rating else "") + tail
    if "；" in t:
        tail = t.rsplit("；", 1)[-1].strip(" ：:，,、；")
        if 10 <= len(tail) <= limit - (5 + len(rating)):
            return (f"整体{rating}：" if rating else "") + tail
    cut = max(t.rfind(p, 0, limit) for p in "；，、")
    candidate = (t[:cut] if cut >= 16 else t[:limit]).rstrip("；，、")
    for left, right in (("（", "）"), ("「", "」"), ("“", "”")):
        if candidate.count(left) > candidate.count(right):
            candidate = candidate[:candidate.rfind(left)].rstrip("；，、")
    return candidate + "。"


def _digest_label(text):
    m = re.match(r"^([^：:\n]{1,24})[：:]\s*(.+)$", text or "")
    if not m:
        return "", text or ""
    label = m.group(1).strip()
    if re.search(r"\d{4}[-年]", label) or len(label) > 24 \
            or re.search(r"[，。；！？]", label):
        return "", text or ""
    return label, m.group(2).strip()


def _digest_noise(text):
    t = _digest_plain(text)
    return (len(t) < 8 or bool(re.match(
        r"^(?:术语|依据|反例|什么时候算我错|为什么不是|层次精讲|统计|读盘|采信|校验说明|"
        r"符号|读法|本节|本段|本章|写作|出处|检索|覆盖率|引用率)", t))
        or bool(re.search(r"脚本\s*(?:bug|问题)|源码校准|--seed|内部交付", t, re.I))
        or (len(t) < 45 and bool(re.search(r"[：:]\s*$", t))) or bool(re.match(r"^[,，;；、]", t)))


def _digest_topic(value):
    t = _digest_plain(_SUB_NOISE_RE.sub("", str(value or "")))
    t = _CIRCLED_RE.sub("", t)
    t = re.sub(r"^\d+(?:\.\d+)*\s*[、.]?\s*", "", t).strip()
    # 专题标签只留主名；括号里的写作说明与并列项不参与标签，也不能把标题截成半句。
    t = re.sub(r"[（(][^）)]*[）)]", "", t).strip()
    t = re.split(r"\s*(?:[＋+]|——|—)\s*", t)[0].strip()
    if len(t) > 20 and "：" in t:
        prefix = t.split("：", 1)[0].strip()
        if len(prefix) >= 4:
            t = prefix
    return (t if len(t) <= 20 else "").rstrip("：:")


def _digest_candidates(sec):
    """按阅读顺序产出 (专题, 文本)；表格只投影含判断/时间/行动的列。"""
    topic = ""
    for b in sec.get("blocks") or []:
        typ = b.get("type")
        if typ == "subheading":
            topic = _digest_topic(b.get("text"))
            continue
        if typ in ("paragraph", "summary_lead"):
            if b.get("text"):
                yield topic, b["text"]
        elif typ == "list":
            for item in b.get("items") or []:
                yield topic, item
        elif typ in ("summary_cards", "meta_grid"):
            for item in b.get("items") or []:
                label, value = _digest_plain(item.get("label")), _digest_plain(item.get("value"))
                if label and value:
                    yield topic, f"{label}：{value}"
        elif typ == "matrix":
            rows = b.get("rows") or []
            if not rows:
                continue
            head = [_digest_plain(x) for x in rows[0]] if b.get("header") else []
            body = rows[1:] if b.get("header") else rows
            cols = [i for i, h in enumerate(head)
                    if re.search(r"结论|断语|判断|白话|行动|动作|建议|应期|时间|节奏|日期|观察|趋吉|避凶|看什么|做什么|具体做法|忌讳|化解|判定标准|对应现象|能断到什么", h)]
            for row in body:
                cells = [_digest_plain(x) for x in row]
                if not cells:
                    continue
                first = cells[0]
                if len(cells) >= 2 and (re.search(r"结论|定性|总断|应期|行动|建议", first)
                                        or sec.get("role") == "timing"):
                    yield topic, f"{first}：{cells[1]}"
                for i in cols:
                    if i < len(cells) and cells[i]:
                        yield topic, f"{first}：{head[i]}：{cells[i]}"


def _same_digest(a, b):
    def key(s):
        return re.sub(r"[^\w\u4e00-\u9fa5]", "", _digest_plain(s))
    ka, kb = key(a), key(b)
    if not ka or not kb:
        return False
    if ka == kb:
        return True
    return min(len(ka), len(kb)) >= 20 and (ka[:40] in kb or kb[:40] in ka)


def _reading_digest(doc):
    source = doc.get("source_sections") or []
    if not source:
        return {}
    indexed = [(i, sec) for i, sec in enumerate(source)]
    lead_options = []
    meta_lead = _digest_plain(doc.get("meta", {}).get("综合结论") or "")
    meta_body = _digest_label(meta_lead)[1]
    meta_noise = bool(re.search(
        r"^(?:这份断语的可信度|这份画像的可信度|同一个标的|本报告只覆盖|这个\s*\d+\s*分是)|"
        r"结构上答不了|本模块把窗口|一档一卦", meta_body))
    if len(meta_lead) >= 16:
        meta_score = 20 if meta_noise else 105 if len(meta_lead) > 150 else 165
        lead_options.append((-meta_score, -1, -1, meta_lead))
    for si, sec in indexed:
        role = sec.get("role")
        for ci, (topic, raw) in enumerate(_digest_candidates(sec)):
            if _digest_noise(raw):
                continue
            text = _digest_plain(raw)
            label, body = _digest_label(text)
            if re.search(r"^(?:同一个标的|本报告只覆盖|这份断语的可信度|这个\s*\d+\s*分是)|"
                         r"术数答不了|结构上答不了|本模块把|不能一卦|七术叠在", body):
                continue
            score = -1
            if role == "actions" and re.search(r"一句话(?:总断|结论|定性)", label + topic):
                score = 150
            elif re.search(r"主判窗口.*定案", topic):
                score = 120
            elif re.search(r"总体|总断|全局", topic) and re.search(r"结论|判断", label):
                score = 95
            elif "白话" in topic and role not in ("facts", "quotes", "timing", "actions"):
                score = 135
            elif role == "baihua":
                if "术语" in label and "白话" not in label:
                    continue
                if re.search(r"问事解读|白话|落到你|总断|结论", label):
                    score = 125
                elif not label:
                    score = 105
            elif role == "summary":
                if re.search(r"一句话|定性|结论|总断", label) or not label:
                    score = 140 if len(meta_lead) > 150 and re.search(r"总断|一句话", topic + label) else 70
            elif re.search(r"结论|定性|总断", label) and topic:
                score = 35
            if score >= 0 and len(body) >= 16 \
                    and not re.fullmatch(r"(?:综合|合计|总分)?\s*[\d.]+\s*(?:/\s*100|分)?\s*(?:→|＝|=)?\s*(?:上上|上吉|中上|中平|中下|下平|下下|吉|凶|平)?[。]?", body):
                lead_options.append((-score, si, ci, body))
    if lead_options:
        lead_raw = min(lead_options)[3]
    else:
        lead_raw = doc.get("meta", {}).get("综合结论") or ""
    lead = _digest_clip(lead_raw, 190)
    cover = _digest_cover(lead)

    # 每个专题先保留最强的一条；先覆盖不同章节，再补同章的其他重要专题。
    topic_best = {}
    order = 0
    for si, sec in indexed:
        role = sec.get("role")
        title = sec.get("title") or ""
        if role in ("facts", "quotes", "baihua", "timing", "actions") \
                or re.search(r"边界|免责|确定性标注|分歧并列|评级精讲", title):
            continue
        # 盘面解读类小段（术语解读／白话／落到你）是过程文字，不当结论要点；
        # 要点只从「分步解读／专项断事／结论摘要」这类下了判断的段里取。
        if role == "custom" and not re.search(r"分步|专项|五件套|结论|评级", title):
            continue
        sec_name = _split_head(_source_title(sec))[0]
        for topic, raw in _digest_candidates(sec):
            order += 1
            if _digest_noise(raw):
                continue
            text = _digest_plain(raw)
            label, body = _digest_label(text)
            labelled = bool(re.search(r"结论|定性|总断|判断|白话|落到你|问事解读|一句话", label))
            if not labelled and not (role == "summary" and not label):
                continue
            if len(body) < 10 or re.search(r"^层次精讲", body):
                continue
            if re.fullmatch(r"(?:综合|合计|总分)?\s*[\d.]+\s*(?:/\s*100|分)?\s*(?:→|＝|=)?\s*(?:上上|上吉|中上|中平|中下|下平|下下|吉|凶|平)?[。]?", body):
                continue
            score = 20 + (45 if re.search(r"结论|定性|总断|一句话", label) else 0) \
                + (6 if re.search(r"白话|落到你|问事解读", label) else 0) \
                + (35 if re.search(r"专项断事|多维五件套|分步解读", title) else 0) \
                + (12 if role == "summary" else 0) + (6 if 24 <= len(body) <= 180 else 0) \
                - (18 if len(body) > 150 else 0) - (12 if re.search(r"落到你", label) else 0)
            name = _digest_topic(topic) or ("总断" if role == "summary" else sec_name)
            if re.search(r"一句话总断|白话总断|吉凶总断", name):
                continue
            if name == "分步解读" or re.match(r"为什么", name) or re.search(r"七级评级|层次精讲|白话总结|今日可行", name) \
                    or re.match(r"这一条不改变|这不改变", body):
                continue
            item = {"sec": si, "topic": name, "text": _digest_clip(body, 115),
                    "score": score, "order": order}
            key = (si, name)
            old = topic_best.get(key)
            if old is None or (item["score"], -item["order"]) > (old["score"], -old["order"]):
                topic_best[key] = item

    candidates = list(topic_best.values())
    first_by_sec = {}
    for item in candidates:
        old = first_by_sec.get(item["sec"])
        if old is None or (item["score"], -item["order"]) > (old["score"], -old["order"]):
            first_by_sec[item["sec"]] = item
    ordered = sorted(first_by_sec.values(), key=lambda x: (-x["score"], x["sec"]))
    ordered += sorted((x for x in candidates if first_by_sec[x["sec"]] is not x),
                      key=lambda x: (-x["score"], x["order"]))
    points = []
    for item in ordered:
        if _same_digest(item["text"], lead) or any(_same_digest(item["text"], p["text"]) for p in points):
            continue
        points.append({"label": item["topic"], "text": item["text"]})
        if len(points) >= 5:
            break

    # 无卷首总断的条目型报告，用正文已有的事业、财务、时机结论合成主句，不新造判断。
    if meta_noise and "其他" in str(doc.get("meta", {}).get("方法") or ""):
        core = []
        for sec in source:
            for topic, raw in _digest_candidates(sec):
                if not re.search(r"事业|财务|时机", topic):
                    continue
                label, body = _digest_label(_digest_plain(raw))
                if re.search(r"结论|定性", label) and not _digest_noise(raw):
                    core.append(_digest_clip(body, 100).rstrip("。"))
        core = list(dict.fromkeys(core))
        if core:
            lead = "；".join(core[:3]) + "。"
            cover = _digest_cover(lead)

    def best_detail(kind):
        options = []
        for si, sec in indexed:
            role = sec.get("role")
            for ci, (topic, raw) in enumerate(_digest_candidates(sec)):
                if _digest_noise(raw):
                    continue
                text = _digest_plain(raw)
                label, body = _digest_label(text)
                context = label + topic
                if kind == "timing":
                    if re.match(r"^[（(［\[]", body):
                        continue
                    if not (role == "timing" or re.search(r"应期|时机|时间窗口|时间锚点|关键节点|婚期", context)):
                        continue
                    score = (65 if (re.search(r"应期|时机", topic) and re.search(r"结论|定性", label))
                                    or re.search(r"时间窗口|时间锚点", label) else 0) \
                        + (30 if role == "timing" else 0) \
                        + (36 if re.search(r"应期|节奏|窗口|首选|时间|节点", context) else 0) \
                        + (26 if re.search(r"\d+\s*(?:日|天|周|月|年|岁)|\d{1,2}[/-]\d{1,2}|\d+\s*[–—-]\s*\d+|立春|冬至", context + body) else 0) \
                        + (20 if len(body) >= 30 else 0) \
                        + (24 if re.search(r"主取|基本区间|主应期|区间|首选", body) else 0) \
                        + (15 if re.search(r"中年|当前|今年|明年|未来", body) else 0) \
                        + (10 if re.search(r"首选|次选|主应期|落地|回音|启动|行动|下一步", body) else 0) \
                        - (95 if re.search(r"如下|按上表|理由|原文|《|直接可算|不推到|只取近合|该乘|卦数法|动爻法|变卦法", body) else 0) \
                        - (12 if re.search(r"观察刻度|不是承诺", body) else 0) \
                        - (42 if len(body) < 55 and re.search(r"断不了|难定|不给|无应期|只到|不是剧本", body) else 0) \
                        - (45 if re.match(r"(?:B、C)", body) or re.search(r"第二个点|近期观察点", body) else 0) \
                        - (75 if re.search(r"交画像|命中/偏移|交互", body) else 0) \
                        - (70 if re.match(r"(?:若|如果)", body) and re.search(r"取错|重排|反例|不成立|作废", body) else 0)
                else:
                    if not (role == "actions" or re.search(r"行动建议|行动清单|趋吉|避凶|一小步|怎么用这份报告|核心三件事", topic)):
                        continue
                    score = (85 if re.search(r"今日可行|一小步|一句白话|行动版", topic) else 0) \
                        + (20 if re.search(r"白话总结", topic) else 0) \
                        + (45 if re.search(r"趋吉|行动建议|行动清单|核心三件事", context) else 0) \
                        + (20 if re.search(r"避凶", context) else 0) \
                        + (34 if re.search(r"趋吉|避凶|行动|动作|建议|一句话|宜|忌|首选|今日", context) else 0) \
                        + (30 if re.match(r"(?:宜|忌|别|先|后|勿|不要|避免|不宜|把|按|选|用|找|拍|挂|放|清|检查|确认|整理|问|发|约|挪|留|记录|准备|复核|观察|喊|翻|补|换|借|今天|今晚|现在|本周|立刻|\d{1,2}[/-]\d{1,2})", body) else 0) \
                        + (12 if re.search(r"\d|先|后|别|宜|忌|勿|不要|避免|方位|今天|本周", body) else 0) \
                        - (55 if re.match(r"(?:这是|它是|这一格|这一场|这一课|典型|说明|意味着|因为|所以)", body) else 0) \
                        - (90 if re.search(r"我的\s*KPI|脚本|本报告", body) else 0)
                if len(body) >= 6:
                    options.append((-score, si, ci, label, body))
        if kind == "actions" and not options:
            for si, sec in indexed:
                for ci, (topic, raw) in enumerate(_digest_candidates(sec)):
                    text = _digest_plain(raw)
                    label, body = _digest_label(text)
                    if re.search(r"结论|定性", label) and re.search(r"宜|不宜|不要|别", body) \
                            and re.search(r"事业|财务|人际|时机", topic) and not _digest_noise(raw):
                        score = 30 if re.search(r"事业|财务", topic) else 10
                        options.append((-score, si, ci, label, body))
        if not options:
            return ""
        chosen = min(options)
        if kind == "timing":
            nodes = [x for x in options if re.match(r"T\+", x[3]) and x[4].startswith("看什么")]
            if len(nodes) >= 2:
                nodes = sorted(nodes, key=lambda x: (x[1], x[2]))
                seen_nodes = set()
                texts = []
                for node in nodes:
                    if node[3] in seen_nodes:
                        continue
                    seen_nodes.add(node[3])
                    texts.append(f"{node[3]} {re.sub(r'^看什么[：:]', '看', node[4])}")
                return _digest_clip("；".join(texts), 155)
        label, body = chosen[3], chosen[4]
        if kind == "timing" and "——" in body:
            head, tail = body.rsplit("——", 1)
            # 时间结论后的短盘面注脚（如「——鼻直圆」）不是时间信息，主句完整时不带进总结。
            if re.search(r"\d", head) and len(tail) <= 18 and not re.search(
                    r"是|宜|忌|能|可|要|不|会|应|将|得|有|无|在|为|从|到|成|败|守|动|等|待|稳|顺|强|弱|吉|凶|平|前|后|起|止|开|收|落", tail):
                body = head.rstrip()
        if kind == "timing" and re.match(r"T\+", label):
            body = f"{label}：{body}"
        return _digest_clip(body, 155)

    boundary_options = []
    for si, sec in indexed:
        title = sec.get("title") or ""
        for ci, (topic, raw) in enumerate(_digest_candidates(sec)):
            if _digest_noise(raw):
                continue
            text = _digest_plain(raw)
            label, body = _digest_label(text)
            if re.fullmatch(r"(?:本盘|风险)?边界", label):
                priority = 0
            elif re.fullmatch(r"(?:本盘|风险)?边界", topic):
                priority = 1
            elif re.search(r"边界|免责声明", title) and not re.search(r"趋吉|避凶|行动|建议|宜|忌", label):
                priority = 2
            else:
                continue
            if len(body) < 12 or (len(body) < 30 and "严格遵守" in body) \
                    or re.search(r"[：:]\s*$", body):
                continue
            if re.search(r"段[①-⑩0-9]|本模块", body):
                priority += 4
            if re.search(r"只记录|不得|不作|不推|不替代|未接|无行情|不构成", body):
                priority = max(0, priority - 2)
            elif not re.search(r"不能|不给", body):
                priority += 3
            else:
                priority += 2
            boundary_options.append((priority, si, ci, body))
    if boundary_options:
        boundary_body = min(boundary_options)[3]
        prohibition = re.search(r"不得[^。]*。", boundary_body)
        if len(boundary_body) > 100 and prohibition:
            boundary_body = prohibition.group(0)
        boundary = _digest_clip(boundary_body, 110)
    else:
        boundary = ""

    # 白话总结：底稿里最像「说人话」的那一段，封面结论与结尾总结都以它为骨。
    # 它通常是小节（4.3／8.3）而不是大段标题，所以要按子标题往下取整段。
    plain = ""
    for si, sec in indexed:
        grab, best = False, ""
        for b in sec.get("blocks") or []:
            typ = b.get("type")
            if typ == "subheading":
                grab = "白话总结" in (b.get("text") or "")
                continue
            if not grab or typ not in ("paragraph", "summary_lead"):
                continue
            raw = b.get("text") or ""
            if _digest_noise(raw):
                continue
            label, body = _digest_label(_digest_plain(raw))
            if label and not re.search(r"白话|总断|结论|说人话", label):
                continue
            if len(body) > len(best):
                best = body
        if len(best) > 40:
            plain = re.sub(r"^(?:说人话|一句话白话)[——:：\s]*", "", best).strip()
            break
    if not plain:
        # 没有「白话总结」小节时，退一步在「白话／一句白话」小节里取最长的一段，
        # 它通常就是作者把整盘翻成人话的那一段（如「一句白话」「问事解读」）。
        best = ""
        for si, sec in indexed:
            grab = False
            for b in sec.get("blocks") or []:
                typ = b.get("type")
                if typ == "subheading":
                    grab = "白话" in (b.get("text") or "")
                    continue
                if not grab or typ not in ("paragraph", "summary_lead"):
                    continue
                raw = b.get("text") or ""
                if _digest_noise(raw):
                    continue
                _, body = _digest_label(_digest_plain(raw))
                if len(body) > len(best):
                    best = body
        if len(best) > 40:
            plain = re.sub(r"^(?:说人话|一句话白话)[——:：\s]*", "", best).strip()
    if not plain:
        # 最后兜底：全文里最长的一段「说人话——」，比评分句更适合当结尾主句。
        best = ""
        for si, sec in indexed:
            for b in sec.get("blocks") or []:
                if b.get("type") not in ("paragraph", "summary_lead"):
                    continue
                m = re.search(r"(?:说人话|说白了)\s*[—–-]+\s*(.+)$",
                              _digest_plain(b.get("text") or ""), re.S)
                if m and len(m.group(1)) > len(best):
                    best = m.group(1).strip()
        plain = best
    return {"cover": cover, "lead": lead, "plain": plain, "points": points,
            "timing": best_detail("timing"), "action": best_detail("actions"),
            "boundary": boundary}


_CODE_FIELD_RE = re.compile(r"(?<![A-Za-z])F\d{2}")
_CODE_NOTE_RE = re.compile(r"[（(]\s*脚本\s*[）)]")


def _code_text(s):
    """代码块（字符画）对外文本：等宽替换内部标记，保持字符画对齐。"""
    s = _CODE_NOTE_RE.sub("　" * 4, str(s or ""))
    s = _CODE_FIELD_RE.sub("   ", s)
    return s.replace("脚本", "盘面")


def _md_cell(value):
    return _public(value).replace("|", "\\|").replace("\n", " ")


def _strip_inline_html(s):
    """把 md 块里已转成行内 HTML 的标签还原回 Markdown，供 .md 产物使用。"""
    s = re.sub(r"</?b>", "**", s or "")
    s = re.sub(r"</?i>", "*", s)
    s = re.sub(r"<code>(.*?)</code>", r"`\1`", s)
    s = re.sub(r'<a href="[^"]*">(.*?)</a>', r"\1", s)
    return s


def _source_blocks_md(blocks):
    """把适配器解析出的数据块渲染成报告组件，而不是回贴原始文本。"""
    out = []
    for b in blocks or []:
        typ = b.get("type")
        if typ == "meta_grid":
            out.extend(["| 项目 | 内容 |", "|---|---|"])
            for x in b.get("items") or []:
                out.append(f"| {_md_cell(x['label'])} | {_md_cell(x['value'])} |")
            out.append("")
        elif typ == "bazi_chart":
            pillars = b.get("pillars") or []
            out.append("| 项目 | " + " | ".join(_md_cell(p["label"]) for p in pillars) + " |")
            out.append("|---|" + "---|" * len(pillars))
            out.append("| 干支 | " + " | ".join(_md_cell(p["ganzi"]) for p in pillars) + " |")
            for key, label in (("shishen", "十神"), ("wuxing", "五行"),
                               ("hidden", "藏干十神"), ("nayin", "纳音"),
                               ("dishi", "地势"), ("kongwang", "空亡")):
                if any(p.get(key) for p in pillars):
                    out.append(f"| {label} | " + " | ".join(_md_cell(p.get(key, "")) for p in pillars) + " |")
            for key, value in b.get("extra_rows") or []:
                out.append(f"| {_md_cell(key)} | " + " | ".join([_md_cell(value)] + [""] * (len(pillars) - 1)) + " |")
            out.append("")
        elif typ == "meters":
            out.extend([f"### {_report_label(b.get('title'))}", "", "| 五行 | 力量 |", "|---|---|"])
            for x in b.get("items") or []:
                out.append(f"| {_md_cell(x['label'])} | {x['value']:.1f}% |")
            out.append("")
        elif typ == "card_group":
            out.extend([f"### {_report_label(b.get('title'))}", ""])
            for x in b.get("items") or []:
                verdict = f"〔{x['verdict']}〕" if x.get("verdict") else ""
                meta = f" {x['meta']}" if x.get("meta") else ""
                desc = f" — {x['desc']}" if x.get("desc") else ""
                out.append(f"- **{_public(x['title'])}**{verdict}{meta}{desc}")
            out.append("")
        elif typ == "notice":
            out.extend([f"### {_report_label(b.get('title'))}", ""])
            if b.get("text"):
                out.extend([_public(b["text"]), ""])
            out.extend([f"- {_public(x)}" for x in b.get("items") or []])
            out.append("")
        elif typ == "luck_cycle":
            out.extend([f"### {_report_label(b.get('title'))}", "",
                        " → ".join(_public(x) for x in b.get("items") or []), ""])
        elif typ == "reasoning":
            out.append(f"**综合结论：{_public(b.get('verdict') or '中')}**")
            out.append("")
            out.extend(["| 推理项 | 判定 | 依据 |", "|---|---|---|"])
            for x in b.get("items") or []:
                out.append(f"| {_md_cell(x['label'])} | {_md_cell(x['verdict'])} | {_md_cell(x['detail'])} |")
            out.append("")
            for note in b.get("notes") or []:
                out.extend([_public(note), ""])
        elif typ == "summary_lead":
            out.extend([f"**{_public(b.get('text'))}**", ""])
        elif typ == "summary_cards":
            out.extend(["| 摘要项 | 结论 |", "|---|---|"])
            for x in b.get("items") or []:
                out.append(f"| {_md_cell(x['label'])} | {_md_cell(x['value'])} |")
            out.append("")
        elif typ == "score_grid":
            out.extend(["| 旺衰维度 | 得分 | 依据 |", "|---|---|---|"])
            for x in b.get("items") or []:
                out.append(f"| {_md_cell(x['label'])} | {_md_cell(x['score'])} | {_md_cell(x['hint'])} |")
            out.append("")
        elif typ == "chain":
            for idx, item in enumerate(b.get("items") or [], 1):
                out.append(f"{idx}. {_public(item)}")
            out.append("")
        elif typ == "subheading":
            t = _strip_inline_html(_head_text(b.get("text"))) if b.get("md") else _public(b.get("text"))
            out.extend([f"### {t}", ""])
        elif typ == "rows":
            out.extend(["| 项目 | 内容 |", "|---|---|"])
            for row in b.get("rows") or []:
                out.append(f"| {_md_cell(_report_label(row[0]))} | {_md_cell(row[1])} |")
            out.append("")
        elif typ == "matrix":
            rows = b.get("rows") or []
            width = max((len(r) for r in rows), default=0)
            if width:
                normalized = [list(r) + [""] * (width - len(r)) for r in rows]
                normalized = _tidy_grid(normalized, _cell_clean)
                width = len(normalized[0])
                head = normalized[0] if b.get("header") else ["项目"] + [f"内容{i}" for i in range(1, width)]
                body = normalized[1:] if b.get("header") else normalized
                is_md = b.get("md")
                mc = (lambda x: _md_cell(_strip_inline_html(x))) if is_md else _md_cell
                out.append("| " + " | ".join(mc(x) for x in head) + " |")
                out.append("|" + "---|" * width)
                for row in body:
                    out.append("| " + " | ".join(mc(x) for x in row) + " |")
                out.append("")
        elif typ == "list":
            if b.get("md"):
                out.extend([f"- {_strip_inline_html(_public(x))}" for x in b.get("items") or []])
            else:
                out.extend([f"- {_public(x)}" for x in b.get("items") or []])
            out.append("")
        elif typ == "quote":
            out.append(f"> **【{_public(b.get('verdict'))}】**「{_public(b.get('text'))}」  ")
            out.append(f"> ——《{_public(b.get('book'))}》")
            out.append("")
        elif typ == "blockquote":
            for ln in (_public(b.get("text")) or "").split("\n"):
                out.append(f"> {_strip_inline_html(ln)}")
            out.append("")
        elif typ == "code":
            out.extend(["```text", _code_text(b.get("text")), "```", ""])
        elif typ in ("diagram", "palace_grid"):
            out.extend(["```text", _code_text(b.get("raw") or b.get("text")), "```", ""])
        elif typ.startswith("chart_"):
            # Markdown 侧保留盘面素描；HTML 侧是结构化盘图
            if b.get("raw"):
                out.extend(["```text", _code_text(b.get("raw")), "```", ""])
        elif typ == "data":
            out.extend(["<details><summary>校验数据</summary>", "", "```text",
                        str(b.get("text") or ""), "```", "", "</details>", ""])
        else:
            if b.get("md"):
                out.extend([_strip_inline_html(_public(b.get("text"))), ""])
            else:
                out.extend([_public(b.get("text")), ""])
    return "\n".join(out).strip("\n")


_GATE_GOOD = ("开门", "休门", "生门")
_GATE_BAD = ("死门", "惊门", "伤门")


def _cell_clean(x):
    """表格单元清洗结果的「是否还有内容」判定用：剥标签、降噪、去纯标点。"""
    return re.sub(r"[\s—\-－、，；]", "", _public(re.sub(r"<[^>]+>", "", str(x or ""))))


def _tidy_grid(rows, clean):
    """整列清洗后为空的列（多是被剥掉的内部依据列）直接删掉，表里不留空列。"""
    if not rows or len(rows) < 2:
        return rows
    width = max(len(r) for r in rows)
    norm = [list(r) + [""] * (width - len(r)) for r in rows]
    keep = [i for i in range(width) if any(clean(r[i]) for r in norm[1:])]
    if not keep or len(keep) == width:
        return norm
    return [[r[i] for i in keep] for r in norm]


def _find_col(names, *keys):
    for i, h in enumerate(names):
        if any(k in h for k in keys):
            return i
    return -1


def _palace_rows_html(names, rows, cell):
    """九宫全量表 → 逐宫一行：左宫位，右三行（门星神／天地暗干／克应四害）。"""
    idx = [("gate", ("八门", "门")), ("star", ("九星", "星")), ("god", ("八神", "神")),
           ("tian", ("天盘干", "天盘")), ("di", ("地盘干", "地盘")), ("an", ("暗干",)),
           ("keying", ("克应",)), ("harm", ("四害",)), ("wx", ("五行",))]
    pos = {k: _find_col(names, *v) for k, v in idx}

    def get(row, key):
        i = pos.get(key, -1)
        return cell(row[i]) if 0 <= i < len(row) else ""

    blocks = []
    for row in rows:
        name = cell(row[0]) if row else ""
        wx = get(row, "wx")
        gate, star, god = get(row, "gate"), get(row, "star"), get(row, "god")
        harm = get(row, "harm")
        if harm in ("无", "—", "-", "/", "／"):
            harm = ""
        tone = "xiong" if harm else (
            "ji" if gate in _GATE_GOOD else "xiong" if gate in _GATE_BAD else "")
        line1 = "".join(f'<span class="pd-k">门</span><span class="pd-v">{gate}</span>' if gate else "")
        line1 += "".join(f'<span class="pd-k">星</span><span class="pd-v">{star}</span>' if star else "")
        line1 += "".join(f'<span class="pd-k">神</span><span class="pd-v">{god}</span>' if god else "")
        line2 = "".join(f'<span class="pd-k">{k}</span><span class="pd-v">{get(row, key)}</span>'
                        for k, key in (("天盘", "tian"), ("地盘", "di"), ("暗干", "an"))
                        if get(row, key))
        lines = [f'<div class="pd-line">{x}</div>' for x in (line1, line2) if x]
        keying = get(row, "keying")
        if keying:
            lines.append(f'<div class="pd-line"><span class="pd-k">克应</span>{keying}</div>')
        if harm:
            lines.append(f'<div class="pd-line"><span class="pd-k">四害</span>'
                         f'<span class="pd-bad">{harm}</span></div>')
        blocks.append(f'<div class="pd-row {tone}"><div class="pd-head"><b>{name}</b>'
                      f'<span>{wx}</span></div><div class="pd-body">{"".join(lines)}</div></div>')
    return f'<div class="palace-detail">{"".join(blocks)}</div>'


_POINT_RE = re.compile(r'^\s*(?:<b>([^<>]{2,10})</b>|([^<>：:\n]{2,10}?))\s*[：:]\s*')
_LONE_LABEL_RE = re.compile(r'^\s*<b>([^<>]{2,14})</b>\s*[：:]\s*$')
_POINT_KEYS = ("结论", "定性", "判词", "综合判断", "术语解读", "术语", "白话",
               "落到你", "套到", "反例", "什么时候算我错", "依据", "证据", "原文",
               "一门深入", "怎么读", "一句话")
_POINT_HEAD_KEYS = ("结论", "定性", "判词", "综合判断", "一句话定性", "术语解读")


def _label_of(text):
    """正文导语 `<b>标签</b>：` → (标签, 正文)。非导语返回空标签。"""
    m = _POINT_RE.match(text or "")
    if not m:
        return "", text or ""
    label = (m.group(1) or m.group(2)).strip()
    if not (2 <= len(label) <= 10) or re.search(r"[。，、；：！？「」『』（）()]+", label):
        return "", text or ""
    if re.match(r"^[①-⑳]", label):
        return "", text or ""
    return label, text[m.end():]


def _step_html(text):
    """「② 本报告取谁：…」这类编号小节 → 编号 + 小题 + 正文，四处分歧一个版式。"""
    s = re.sub(r"^\s*<b>([^<>]*?)</b>\s*([：:]?)", r"\1\2", str(text or ""))
    m = re.match(r"^\s*([①-⑳])\s*([^：:<>\n]{0,16})[：:]?\s*(.*)$", s, re.S)
    if not m:
        return None
    num, title, body = m.group(1), m.group(2).strip(), m.group(3).strip()
    if not title and not body:
        return None
    title_html = f'<b>{_e(title)}</b>' if title else ""
    body_html = f'<p>{body}</p>' if body else ""
    return (f'<div class="step-row"><span class="step-n">{_e(num)}</span>'
            f'<div class="step-v">{title_html}{body_html}</div></div>')


def _point_html(text):
    """正文里「结论／术语解读／白话／落到你身上／套到本卦／什么时候算我错」等导语 → 带标签的版式块。"""
    label, body = _label_of(text)
    if not label:
        return None
    if not any(k in label for k in _POINT_KEYS) and len(label) > 8:
        return None
    return (f'<p class="source-p point" data-k="{_e(label)}">'
            f'<span class="p-label">{_e(label)}</span>{body}</p>')


def _verdict_card_html(items):
    """把同一专题的五件套合成一卡：结论作卡头，其余依据与白话作卡体。"""
    texts = [_public(x) for x in items or [] if str(x or "").strip()]
    head_i = -1
    for i, text in enumerate(texts):
        m = _POINT_RE.match(text)
        if m and any(k in (m.group(1) or m.group(2)) for k in _POINT_HEAD_KEYS):
            head_i = i
            break
    head = ""
    if head_i >= 0:
        m = _POINT_RE.match(texts[head_i])
        head = (f'<div class="vc-head" data-k="{_e(m.group(1) or m.group(2))}">'
                f'<span>{_e(m.group(1) or m.group(2))}</span>'
                f'<div class="vc-conclusion">{texts[head_i][m.end():]}</div></div>')
    body = []
    for i, text in enumerate(texts):
        if i == head_i:
            continue
        body.append(_point_html(text) or f'<p class="source-p">{text}</p>')
    return f'<article class="verdict-card">{head}<div class="vc-body">{"".join(body)}</div></article>'


def _coalesce_verdict_blocks(blocks):
    """相邻 point 段、以及五件套列表 → verdict_card；普通列表与单段保持原样。"""
    out, pending = [], []

    def flush():
        if len(pending) >= 2:
            out.append({"type": "verdict_card", "items": [b.get("text") for b in pending]})
        else:
            out.extend(pending)
        pending.clear()

    for b in blocks or []:
        typ = b.get("type")
        if typ == "list" and b.get("md"):
            items = b.get("items") or []
            count = sum(1 for x in items
                        if (l := _label_of(_public(x))[0]) and any(k in l for k in _POINT_KEYS))
            has_head = any((m := _POINT_RE.match(_public(x)))
                           and any(k in (m.group(1) or m.group(2)) for k in _POINT_HEAD_KEYS) for x in items)
            if len(items) >= 2 and (count >= 2 or has_head):
                flush()
                out.append({"type": "verdict_card", "items": items})
                continue
        if typ == "paragraph" and b.get("md") and _point_html(_public(b.get("text"))):
            pending.append(b)
            continue
        flush()
        out.append(b)
    flush()
    return out


def _palace_html(b):
    """九宫格：每宫一卡（宫名／门／星／神／天地盘干／四害），门与四害直接着色。"""
    cells = []
    for row in b.get("cells") or []:
        for c in row:
            if not c:
                continue
            gate = c.get("gate") or ""
            tone = c.get("tone") or (
                "xiong" if c.get("mark") else
                "ji" if gate in _GATE_GOOD else
                "xiong" if gate in _GATE_BAD else "")
            inner = [f'<div class="p-name">{_e(c.get("name"))}</div>']
            if gate:
                inner.append(f'<div class="p-gate">{_e(gate)}</div>')
            if c.get("star"):
                inner.append(f'<div class="p-star">{_e(c["star"])}</div>')
            if c.get("god"):
                inner.append(f'<div class="p-god">{_e(c["god"])}</div>')
            gan = c.get("gan") or ""
            if gan:
                a, _, d = gan.partition("/")
                inner.append('<div class="p-gan"><b>%s</b><em>/</em><i>%s</i></div>'
                             % (_e(a), _e(d or "—")))
            for x in c.get("other") or []:
                tone_x = ("xiong" if "🔴" in x else "ji" if "🟢" in x
                          else "blue" if "🔵" in x else "")
                if tone_x:
                    inner.append(f'<div class="p-x tone {tone_x}">'
                                 f'{_e(re.sub(r"[🟢🔴🔵]", "", x))}</div>')
                else:
                    inner.append(f'<div class="p-x">{_e(x)}</div>')
            if c.get("mark"):
                inner.append(f'<div class="p-mark">{_e(c["mark"])}</div>')
            cells.append(f'<div class="palace {tone}">{"".join(inner)}</div>')
    cap = b.get("cap") or ""
    cap_html = f'<figcaption class="pan-cap">{_e(cap)}</figcaption>' if cap else ""
    foot = "".join(f"<span>{_e(x)}</span>" for x in b.get("foot") or [])
    foot_html = f'<div class="pan-foot">{foot}</div>' if foot else ""
    return (f'<figure class="pan-card">{cap_html}'
            f'<div class="palace-grid">{"".join(cells)}</div>{foot_html}</figure>')


def _diagram_html(b):
    """非九宫字符画（六爻/梅花/紫微/金口诀等）：统一进「盘面卡」，框前作标题、框后作注脚。"""
    head = (b.get("head") or "").strip()
    cap_html = f'<figcaption class="pan-cap">{_e(head)}</figcaption>' if head else ""
    art = _e(_code_text(b.get("text")))
    chips, notes = [], []
    for x in b.get("foot") or []:
        if re.search(r"[：:]", x) and len(x) > 12:
            notes.append(f'<span class="plain">{_e(_public(x))}</span>')
            continue
        for part in re.split(r"\s*[·｜|]\s*", x):
            if part.strip():
                chips.append(f"<span>{_e(_public(part))}</span>")
    foot_html = (f'<div class="pan-foot">{"".join(chips)}{"".join(notes)}</div>'
                 if (chips or notes) else "")
    return (f'<figure class="pan-card">{cap_html}'
            f'<pre class="pan-art">{art}</pre>{foot_html}</figure>')


def _chart_foot(b):
    """盘图注脚：短句做 chip，「读法/符号/…：」做小注。"""
    chips, notes = [], []
    for x in b.get("foot") or []:
        x = re.sub(r"^\s*\**F\s*编号.*$", "", x).strip()
        if not x:
            continue
        if re.search(r"T\+\d+\s*[─—]{2,}", x):
            timeline = re.sub(r"\s*[─—]{2,}\s*", " → ", _public(x))
            timeline = re.sub(r"^数轴\s*[：:]", "观察节点：", timeline)
            notes.append(f'<span class="plain">{_e(timeline)}</span>')
            continue
        if re.match(r"^(读法|符号|口径|注|图例)", x) or len(x) > 34:
            notes.append(f'<span class="plain">{_e(_public(x))}</span>')
            continue
        for part in re.split(r"\s*[·｜|]\s*", x):
            if part.strip():
                chips.append(f"<span>{_e(_public(part))}</span>")
    if not (chips or notes):
        return ""
    return f'<div class="pan-foot">{"".join(chips)}{"".join(notes)}</div>'


def _chart_wrap(b, inner, cls=""):
    cap = b.get("cap") or ""
    cap_html = f'<figcaption class="pan-cap">{_e(cap)}</figcaption>' if cap else ""
    return f'<figure class="pan-card {cls}">{cap_html}{inner}{_chart_foot(b)}</figure>'


def _chart_cols_html(b):
    """卡阵：宫/柱/卦逐格成卡（支持合并格与中宫）。"""
    cols = max(1, int(b.get("cols") or 4))
    cells = []
    for c in b.get("cells") or []:
        span = max(1, int(c.get("span") or 1))
        tone = ""
        if c.get("center"):
            tone = " center"
        inner = []
        if c.get("name"):
            inner.append(f'<div class="ch-name">{_e(_public(c["name"]))}</div>')
        if c.get("hero"):
            inner.append(f'<div class="ch-hero">{_e(_public(c["hero"]))}</div>')
        for ln in c.get("lines") or []:
            k, v = ln.get("k") or "", ln.get("v") or ""
            if not v:
                continue
            if k:
                inner.append(f'<div class="ch-line"><i>{_e(k)}</i><b>{_e(_public(v))}</b></div>')
            else:
                inner.append(f'<div class="ch-line"><b>{_e(_public(v))}</b></div>')
        cells.append(f'<div class="ch-cell{tone}" style="grid-column:span {min(span, cols)}">'
                     f'{"".join(inner)}</div>')
    grid = (f'<div class="ch-grid" style="grid-template-columns:repeat({cols},minmax(0,1fr))">'
            f'{"".join(cells)}</div>')
    return _chart_wrap(b, grid, "chart-cols")


def _chart_panel_html(b):
    """属性面板：一条一条的「标签 + 取值」，取代整块字符画。"""
    groups = []
    for g in b.get("groups") or []:
        rows = []
        for r in g.get("rows") or []:
            label, vals = r.get("label") or "", r.get("vals") or []
            if not vals:
                continue
            vs = vals[0] if len(vals) == 1 else "　".join(vals)
            if label:
                rows.append(f'<div class="ch-row"><span class="k">{_e(_public(label))}</span>'
                            f'<span class="v">{_e(_public(vs))}</span></div>')
            else:
                rows.append(f'<div class="ch-row wide"><span class="v">{_e(_public(vs))}</span></div>')
        if not rows:
            continue
        head = f'<div class="ch-group-h">{_e(_public(g["title"]))}</div>' if g.get("title") else ""
        groups.append(f'<div class="ch-group">{head}{"".join(rows)}</div>')
    return _chart_wrap(b, f'<div class="ch-panel">{"".join(groups)}</div>', "chart-panel")


def _mark_class(t):
    if re.search(r"空|破|冲|刑|墓|煞|凶|失|绝|死", t):
        return "xiong"
    if re.search(r"吉|旺|相|生|成", t):
        return "ji"
    return ""


def _chart_yao_html(b):
    rows = []
    for y in b.get("yaos") or []:
        glyph = "broken" if y.get("glyph") == "broken" else "solid"
        bars = ('<i></i><i></i>' if glyph == "broken" else '<i></i>')
        marks = y.get("marks") or []
        role = "shiy" if any("世" in str(m) for m in marks) else (
            "ying" if any("应" in str(m) for m in marks) else "")
        mark_html = "".join(f'<span class="yao-mk {_mark_class(m)}">{_e(m)}</span>' for m in marks)
        rows.append(f'<div class="yao-row {role}">'
                    f'<span class="yao-pos">{_e(y.get("pos"))}</span>'
                    f'<span class="yao-glyph {glyph}">{bars}</span>'
                    f'<span class="yao-lq">{_e(y.get("lq"))}</span>'
                    f'<span class="yao-shen">{_e(y.get("shen"))}</span>'
                    f'<span class="yao-mks">{mark_html}</span></div>')
    cap = b.get("title") or ""
    cap_html = f'<figcaption class="pan-cap">{_e(cap)}</figcaption>' if cap else ""
    return (f'<figure class="pan-card chart-yao">{cap_html}'
            f'<div class="yao-chart">{"".join(rows)}</div>{_chart_foot(b)}</figure>')


def _chart_wheel_html(b):
    chips = []
    for it in b.get("items") or []:
        roles = "".join(f'<span class="wh-role">{_e(r)}</span>' for r in it.get("roles") or [])
        hot = " hot" if roles else ""
        chips.append(f'<div class="wh-cell{hot}"><b>{_e(it.get("name"))}</b>'
                     f'<span>{_e(it.get("attr") or "")}</span>{roles}</div>')
    route = "".join(f'<div class="wh-step"><i>{_e(r.get("step"))}</i>'
                    f'<span>{_e(r.get("palace"))}</span></div>'
                    for r in b.get("route") or [])
    route_html = f'<div class="wh-route">{"".join(route) and ""}{route}</div>' if route else ""
    return _chart_wrap(b, f'<div class="wh-grid">{"".join(chips)}</div>{route_html}', "chart-wheel")


def _chart_ring_html(b):
    cells = []
    for c in b.get("cells") or []:
        if not c:
            cells.append('<div class="rg-void"></div>')
            continue
        marks = "".join(f'<span class="rg-mk">{_e(m)}</span>' for m in c.get("marks") or [])
        hot = " hot" if marks else ""
        cells.append(f'<div class="rg-cell{hot}"><b>{_e(c.get("name"))}</b>{marks}</div>')
    return _chart_wrap(b, f'<div class="rg-grid">{"".join(cells)}</div>', "chart-ring")


def _chart_hours_html(b):
    cells = []
    for it in b.get("items") or []:
        m = it.get("mark") or ""
        tone = "xiong" if "❌" in m or "凶" in m else ("ji" if "✅" in m or "吉" in m else "flat")
        cells.append(f'<div class="hr-cell {tone}"><b>{_e(it.get("name"))}</b>'
                     f'<span>{_e(m)}</span></div>')
    return _chart_wrap(b, f'<div class="hr-strip">{"".join(cells)}</div>', "chart-hours")


def _chart_table_html(b):
    head = b.get("head") or []
    rows = b.get("rows") or []
    th = ""
    if head:
        th = "<thead><tr>" + "".join(f"<th>{_e(_public(x))}</th>" for x in head) + "</tr></thead>"
    body = "".join("<tr>" + "".join(f"<td>{_e(_public(x))}</td>" for x in r) + "</tr>"
                   for r in rows)
    return _chart_wrap(b, f'<div class="table-wrap"><table class="source-table grid">'
                          f'{th}<tbody>{body}</tbody></table></div>', "chart-table")


def _chart_list_html(b):
    items = []
    for it in b.get("items") or []:
        extra = "".join(f'<p>{_e(_public(x))}</p>' for x in it.get("lines") or [])
        items.append(f'<article class="cl-item"><span class="cl-no">{_e(it.get("no"))}</span>'
                     f'<div class="cl-body"><b>{_e(_public(it.get("head")))}</b>{extra}</div></article>')
    return f'<div class="cl-list">{"".join(items)}</div>'


_CHART_RENDER = {
    "chart_cols": _chart_cols_html,
    "chart_panel": _chart_panel_html,
    "chart_yao": _chart_yao_html,
    "chart_wheel": _chart_wheel_html,
    "chart_ring": _chart_ring_html,
    "chart_hours": _chart_hours_html,
    "chart_table": _chart_table_html,
    "chart_list": _chart_list_html,
}


def _records_html(hnames, body, cell, cap="", mode=""):
    """宽表改「一条一行」的记录清单：首格当条目名，其余列做标签—取值。

    底稿里的七列、八列表格直接摆在纸面上没法读；这里按「一行一条」重排，
    行间只用细虚线分隔（不套卡片边框），既有表格的秩序感，又不至于「一格一格」。
    """
    heads = [_public(re.sub(r"<[^>]+>", "", h or "")).strip() for h in hnames]
    rows = []
    for r in body:
        if not r:
            continue
        head_cell = cell(r[0]) if r else ""
        start = 1
        badge = ""
        if heads and _cell_clean(heads[0]) in ("优先", "序", "序号", "编号", "#", "№"):
            badge = f'<span class="rec-badge">{head_cell}</span>'
            head_cell = cell(r[1]) if len(r) > 1 else ""
            start = 2
        pairs = []
        for i in range(start, len(r)):
            v = cell(r[i])
            if not _cell_clean(v):
                continue
            pairs.append((heads[i] if i < len(heads) else "", v))
        joined = " ".join(_cell_clean(v) for _, v in pairs)
        tone = ""
        if re.search(r"不成立|不适用|无影响|不取", joined):
            tone = "mute"
        elif re.search(r"成立|主线|决定", joined):
            tone = "hot"
        body_html = "".join(f'<div class="rec-f"><i>{_e(h)}</i><span>{v}</span></div>'
                            for h, v in pairs)
        # 十字诀这类「能不能套 + 落点」两字段的记录：把结论提成右上角标签，条目更紧凑
        tag = ""
        if len(pairs) >= 2 and re.search(r"能不能|是否|适用|成立", pairs[0][0]):
            val0 = pairs[0][1]
            tone0 = "bad" if re.search(r"不成立|不适用|不能|不取", val0) else "good"
            tag = f'<span class="rec-tag {tone0}">{val0}</span>'
            body_html = "".join(f'<div class="rec-f"><i>{_e(h)}</i><span>{v}</span></div>'
                                for h, v in pairs[1:])
        head_html = head_cell if head_cell.lstrip().startswith("<b>") else f"<b>{head_cell}</b>"
        rows.append(f'<article class="rec {tone}"><header>{badge}{head_html}{tag}</header>'
                    f'<div class="rec-body">{body_html}</div></article>')
    cap_html = f'<p class="tbl-cap">{_e(cap)}</p>' if cap else ""
    return f'{cap_html}<div class="rec-list {mode}">{"".join(rows)}</div>'


def _matrix_cards_html(hnames, body, cell, cap=""):
    """吉凶判断矩阵：判断项 / 本盘实况 / 矩阵取值 → 三段式判断行，取值做色标。"""
    rows = []
    for r in body:
        item = cell(r[0]) if r else ""
        fact = cell(r[1]) if len(r) > 1 else ""
        val = cell(r[2]) if len(r) > 2 else ""
        tone = ("bad" if re.search(r"凶|克|不能|失陷", val)
                else "good" if re.search(r"吉|能生|上修", val) else "flat")
        key = " key" if re.search(r"初判|综合落档|合计|终判", item) else ""
        rows.append(f'<div class="mx-row{key}"><span class="mx-item">{item}</span>'
                    f'<span class="mx-fact">{fact}</span>'
                    f'<span class="mx-val {tone}">{val}</span></div>')
    cap_html = f'<p class="tbl-cap">{_e(cap)}</p>' if cap else ""
    return f'{cap_html}<div class="mx-list">{"".join(rows)}</div>'


def _score_bars_html(hnames, body, cell, cap=""):
    """七级评级的维度打分表 → 分值条：哪一项把分数拉下来，一眼看得见。"""
    rows = []
    for r in body:
        name = cell(r[0]) if r else ""
        score = _public(re.sub(r"<[^>]+>", "", r[1])) if len(r) > 1 else ""
        why = cell(r[2]) if len(r) > 2 else ""
        m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", score)
        if not m:
            rows.append(f'<div class="sb-row total"><span class="sb-name">{name}</span>'
                        f'<span class="sb-num">{_e(score)}</span><p>{why}</p></div>')
            continue
        val, full = float(m.group(1)), float(m.group(2)) or 1.0
        pct = max(0.0, min(100.0, val / full * 100))
        tone = "bad" if pct < 40 else "mid" if pct < 70 else "good"
        rows.append(f'<div class="sb-row"><div class="sb-top"><span class="sb-name">{name}</span>'
                    f'<span class="sb-num">{_e(score)}</span></div>'
                    f'<div class="sb-track"><span class="sb-fill {tone}" style="width:{pct:.1f}%"></span></div>'
                    f'<p>{why}</p></div>')
    cap_html = f'<p class="tbl-cap">{_e(cap)}</p>' if cap else ""
    return f'{cap_html}<div class="sb-list">{"".join(rows)}</div>'


def _gloss_list_html(items):
    """逐句白话：原文一句 → 白话一句，左右分栏，不再是一长串圆点。"""
    rows = []
    for x in items:
        s = str(x or "").strip()
        if not s:
            continue
        m = re.match(r"^\s*(「[^」]{2,}」)\s*(?:——|—|--)\s*(.+)$", s, re.S)
        q, a = (m.group(1), m.group(2)) if m else ("", s)
        rows.append(f'<div class="gl-row">{f"<p class=gl-q>{q}</p>" if q else ""}'
                    f'<p class="gl-a">{a}</p></div>')
    return f'<div class="gloss">{"".join(rows)}</div>'


def _is_gloss(items):
    if len(items or []) < 2:
        return False
    hit = sum(1 for x in items if re.match(r"^\s*「[^」]{2,}」\s*(?:——|—|--)", str(x)))
    return hit >= max(2, len(items) * 0.6)


def _def_list_html(items, tone=""):
    """「标签：正文」列表 → 左标签右正文的对齐清单（风险边界、病药、缺项）。

    标签太长（如 A／B／C 三说并列）就不切栏，改成带细线的普通段落清单，
    免得把一整句判断挤进 20mm 的窄栏里。
    """
    parsed = []
    for x in items:
        s = str(x or "").strip()
        if not s:
            continue
        label, body = _label_of(s)
        if not label:
            m = re.match(r"^\s*<b>([^<>（）()]{1,10})</b>\s*[：:]\s*(.+)$", s)
            if m:
                label, body = m.group(1), m.group(2)
        parsed.append((label, body if label else s))
    if not parsed:
        return ""
    if not any(label and len(label) <= 10 for label, _ in parsed):
        rows = "".join(f"<p>{body}</p>" for _, body in parsed)
        return f'<div class="plain-list {tone}">{rows}</div>'
    rows = []
    for label, body in parsed:
        if label:
            rows.append(f'<div class="def-row"><span class="def-k">{_e(label)}</span>'
                        f'<div class="def-v">{body}</div></div>')
        else:
            rows.append(f'<div class="def-row"><span class="def-k dot">·</span>'
                        f'<div class="def-v">{body}</div></div>')
    return f'<div class="def-list {tone}">{"".join(rows)}</div>'


def _plain_talk_html(text):
    """「说人话——…」整段 → 单独一块白话提示，不混在正文里。"""
    t = re.sub(r"^\s*<b>\s*", "", str(text or ""))
    if not re.match(r"^(?:说人话|一句话白话)\s*[—–-]+", t):
        return None
    body = re.sub(r"^(?:说人话|一句话白话)\s*[—–-]+\s*", "", t).strip()
    return f'<div class="plain-talk"><p>{body}</p></div>'


def _why_html(text):
    """「为什么不是『中平』：差在…」→ 设问小段，问句与理由分开。"""
    s = re.sub(r"^\s*<b>([^<>]*?)</b>\s*([：:]?)", r"\1\2", str(text or ""))
    m = re.match(r"^(为什么[^：:]{0,30})[：:]\s*(.+)$", s, re.S)
    if not m:
        return None
    return (f'<div class="why"><b>{_e(m.group(1))}</b>'
            f'<p>{m.group(2)}</p></div>')


_CERT_TONES = (("✅", "ok"), ("⚠", "warn"), ("❌", "bad"))


def _cert_html(text):
    """确定性标注：✅／⚠️／❌ 三类信号各成一色块，标签与正文分开。"""
    # 标签本身常带加粗：**✅ 确定（…）**，先剥掉 <b> 再认信号。
    t = re.sub(r"^\s*<b>\s*", "", str(text or ""))
    t = re.sub(r"\s*</b>\s*", " ", t, count=1)
    tone, body = "", t.strip()
    for mark, cls in _CERT_TONES:
        if t.startswith(mark) or t.startswith(mark + "\ufe0f"):
            tone = cls
            body = t[len(mark):].lstrip("\ufe0f ").strip()
            break
    if not tone:
        return None
    m = re.match(r"^([^）]{2,30}）)\s*(.*)$", body, re.S)
    label, rest = (m.group(1), m.group(2)) if m else ("", body)
    head = f'<b>{label}</b>' if label else ""
    return f'<div class="cert {tone}">{head}<p>{rest}</p></div>'


_GRADE_LEVELS = ("上上", "上吉", "中上", "中平", "中下", "下平", "下下")


def _grade_html(text):
    """「七级评级：中下（46/100）」→ 七档刻度带，当前档高亮。"""
    plain = re.sub(r"</?b>", "", str(text or ""))
    m = re.match(r"^\s*(?:七级评级|评级)\s*[：:]\s*([^\s（(]{2,4})\s*[（(]\s*(\d+(?:\.\d+)?)\s*/\s*100\s*[）)]", plain)
    if not m:
        return None
    level, score = m.group(1), m.group(2)
    ticks = "".join(f'<span class="{"on" if lv == level else ""}">{lv}</span>'
                    for lv in _GRADE_LEVELS)
    return (f'<div class="grade"><div class="grade-h"><span>七级评级</span>'
            f'<b>{_e(level)}</b><em>{_e(score)}<i>/100</i></em></div>'
            f'<div class="grade-bar">{ticks}</div></div>')



def _matrix_table_html(hnames, head, body, head_cell, cell, cap_html=""):
    """常规网格表：首列加重、表头留白、窄屏自动折成「标签 + 值」。"""
    labels = [_public(re.sub(r"<[^>]+>", "", x)) for x in head]
    thead = "<thead><tr>" + "".join(f"<th>{head_cell(x)}</th>" for x in head) + "</tr></thead>"
    tbody = "<tbody>" + "".join(
        "<tr>" + "".join(
            f'<td data-label="{_e(labels[i])}">{cell(x)}</td>'
            for i, x in enumerate(row)) + "</tr>"
        for row in body) + "</tbody>"
    cls = "source-table grid" + (" dense" if len(head) >= 6 else "")
    return (f'<div class="table-wrap"><table class="{cls}">{cap_html}'
            f'{thead}{tbody}</table></div>')


_TONE_BY_WORD = (("决定", "foxt"), ("修正", "jade"), ("刻度", "mute"), ("取象", "blue"),
                 ("参考", "mute"))


def _impact_html(hnames, body, cell, cap=""):
    """盘面影响总表：左「项目 + 盘面事实」，右「影响色标 + 一句说明」。

    底稿把三四十个字段全列出来，读者看不过来。这里做取舍：
    决定级、修正级直接展示；刻度、取象、参考与「自检/未判」类记录折进一个可展开区，
    内容一条不丢，但首屏只留真正改判断的那些项。
    """
    i_fact = next((i for i, h in enumerate(hnames) if "盘面事实" in h), 1)
    i_imp = next((i for i, h in enumerate(hnames) if "影响" in h), -1)
    i_note = next((i for i, h in enumerate(hnames) if "说明" in h), -1)
    main, minor = [], []
    for r in body:
        name_raw = _public(re.sub(r"<[^>]+>", "", r[0])) if r else ""
        name = cell(r[0]) if r else ""
        fact = cell(r[i_fact]) if 0 <= i_fact < len(r) else ""
        imp = _public(re.sub(r"<[^>]+>", "", r[i_imp])) if 0 <= i_imp < len(r) else ""
        note = cell(r[i_note]) if 0 <= i_note < len(r) else ""
        tone = next((t for w, t in _TONE_BY_WORD if w in imp), "mute")
        tag = f'<span class="imp-tag {tone}">{_e(imp)}</span>' if imp else ""
        row = (f'<div class="imp-row"><div class="imp-h"><b>{name}</b>'
               f'{f"<span>{fact}</span>" if fact else ""}</div>'
               f'<div class="imp-b">{tag}{f"<span>{note}</span>" if note else ""}</div></div>')
        # 「盘面自检／未判象」是写作者的核对记录；刻度与取象只补细节，不改判断
        secondary = (not re.search(r"决定|修正", imp)
                     or re.search(r"自检|未判|统计|无影响|不适用", name_raw + imp))
        (minor if secondary else main).append(row)
    # 首屏再长就失去意义：决定/修正级最多展开 14 行，其余与细节一起收进折叠区
    if len(main) > 14:
        minor = main[14:] + minor
        main = main[:14]
    cap_html = f'<p class="tbl-cap">{_e(cap)}</p>' if cap else ""
    out = [cap_html, f'<div class="imp-list">{"".join(main)}</div>']
    if minor:
        out.append(f'<details class="imp-more"><summary>再看 {len(minor)} 项细节'
                   f'（应期刻度、取象补充与自检记录）</summary>'
                   f'<div class="imp-list">{"".join(minor)}</div></details>')
    return "".join(out)


def _field_cards_html(hnames, body, cell, cap=""):
    """小表（四路取用、三说并列…）→ 逐行卡片：首格当标题，其余「字段—取值」。"""
    fields = hnames[1:]
    cards = []
    for r in body:
        title = cell(r[0]) if r else ""
        kv = "".join(f'<div class="fc-f"><i>{_e(_public(fields[i - 1]))}</i>'
                     f'<span>{cell(r[i]) if i < len(r) else ""}</span></div>'
                     for i in range(1, len(r)) if i - 1 < len(fields))
        cards.append(f'<article class="fc"><header><b>{title}</b></header>'
                     f'<div class="fc-body">{kv}</div></article>')
    cap_html = f'<p class="tbl-cap">{_e(cap)}</p>' if cap else ""
    return f'{cap_html}<div class="fc-grid">{"".join(cards)}</div>'


def _verdict_grid_html(hnames, body, cell, cap=""):
    """成课／格局判定表（九宗门、格局校验…）：判定列抽成色标，整表紧凑铺开。

    这类表一行一个候选格局，过去被转成一串记录卡片，十几行就要翻两三屏；
    判定才是读者要扫的重点，所以把判定列做成色标、其余列保持紧凑表格。
    """
    di = next((i for i, h in enumerate(hnames) if "判定" in h or "结论" in h), -1)
    if di < 0:
        return ""
    cap_html = f'<caption class="tbl-cap">{_e(cap)}</caption>' if cap else ""
    head = "".join(f"<th>{_e(_public(h))}</th>" for h in hnames)
    rows = []
    for r in body:
        tds = []
        for i, v in enumerate(r):
            if i == di:
                txt = re.sub(r"<[^>]+>", "", str(v)).strip()
                if re.search(r"存疑|两说|部分|待定", txt):
                    cls = "warn"
                elif "成立" in txt and "不成立" not in txt:
                    cls = "ok"
                elif re.search(r"确定|命中|吉", txt) and "不" not in txt[:2]:
                    cls = "ok"
                else:
                    cls = "mute"
                tds.append(f'<td class="vd-cell"><span class="vd-badge {cls}">{cell(v)}</span></td>')
            elif i == 0:
                tds.append(f'<td class="vd-name">{cell(v)}</td>')
            else:
                tds.append(f"<td>{cell(v)}</td>")
        rows.append("<tr>" + "".join(tds) + "</tr>")
    return (f'<div class="table-wrap"><table class="vd-grid">{cap_html}'
            f'<thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>')


def _source_blocks_html(blocks, ctx=""):
    """与 Markdown 共用结构化块，生成表格、列表、引文和专题正文。

    ctx 是所在大段的标题，用来决定同一形状的内容该用哪种读法：
    「风险边界」读成边界清单、「分歧」读成分歧清单、「行动」读成行动清单。
    """
    blocks = _coalesce_verdict_blocks(blocks)
    out = []
    pending_cap = ""
    step_mode = False
    sub = ""
    for b in blocks or []:
        typ = b.get("type")
        if pending_cap and typ != "matrix":
            cls = "grp-label" if typ == "list" else "tbl-cap"
            out.append(f'<p class="{cls}">{_e(pending_cap)}</p>')
            pending_cap = ""
        if typ == "verdict_card":
            out.append(_verdict_card_html(b.get("items")))
        elif typ == "meta_grid":
            cells = "".join(f'<div class="meta-cell"><span class="k">{_e(_report_label(x["label"]))}</span>'
                            f'<span class="v">{_e(_public(x["value"]))}</span></div>'
                            for x in b.get("items") or [])
            out.append(f'<div class="meta-grid">{cells}</div>')
        elif typ == "bazi_chart":
            pillars = []
            for p in b.get("pillars") or []:
                shishen = f'<div class="shishen">{_e(p.get("shishen"))}</div>' if p.get("shishen") else ""
                wuxing = f'<div class="wuxing">{_e(p.get("wuxing"))}</div>' if p.get("wuxing") else ""
                hidden = f'<div class="cang">{_e(_public(p.get("hidden")))}</div>' if p.get("hidden") else ""
                details = " · ".join(_e(p.get(k)) for k in ("nayin", "dishi", "kongwang") if p.get(k))
                detail_html = f'<div class="pillar-meta">{details}</div>' if details else ""
                pillars.append(f'<div class="natal-pillar"><div class="pillar-label">{_e(p["label"])}</div>'
                               f'{shishen}<div class="ganzhi">{_e(p["ganzi"])}</div>{wuxing}{hidden}{detail_html}</div>')
            extras = "".join(f'<div class="natal-extra"><b>{_e(_report_label(k))}</b>'
                             f'<span>{_e(_public(v))}</span></div>' for k, v in b.get("extra_rows") or [])
            extra_html = f'<div class="natal-extras">{extras}</div>' if extras else ""
            out.append(f'<div class="natal-chart">{"".join(pillars)}</div>' + extra_html)
        elif typ == "meters":
            meters = []
            for x in b.get("items") or []:
                value = max(0.0, min(100.0, float(x["value"])))
                meters.append(f'<div class="meter"><div class="meter-head"><b>{_e(x["label"])}</b>'
                              f'<span>{value:.1f}%</span></div><div class="meter-track">'
                              f'<span class="meter-fill" style="width:{value:.1f}%"></span></div></div>')
            out.append(f'<div class="meter-block"><h3>{_e(_report_label(b.get("title")))}</h3>'
                       f'<div class="meter-grid">{"".join(meters)}</div></div>')
        elif typ == "card_group":
            items = []
            for x in b.get("items") or []:
                verdict = x.get("verdict") or ""
                badge = f'<span class="feature-badge {_VERDICT_CLASS.get(verdict, "zhong")}">{_e(verdict)}</span>' if verdict else ""
                meta = f'<span class="meta">{_e(x.get("meta"))}</span>' if x.get("meta") else ""
                desc = f'<p>{_e(_public(x.get("desc")))}</p>' if x.get("desc") else ""
                items.append(f'<article class="feature-item"><header><strong>{_e(_public(x["title"]))}</strong>'
                             f'{badge}{meta}</header>{desc}</article>')
            out.append(f'<section class="feature-group"><h3>{_e(_report_label(b.get("title")))}</h3>'
                       f'<div class="feature-items">{"".join(items)}</div></section>')
        elif typ == "notice":
            text = f'<p>{_e(_public(b.get("text")))}</p>' if b.get("text") else ""
            items = "".join(f"<li>{_e(_public(x))}</li>" for x in b.get("items") or [])
            list_html = f"<ul>{items}</ul>" if items else ""
            out.append(f'<aside class="notice"><h3>{_e(_report_label(b.get("title")))}</h3>'
                       f'{text}{list_html}</aside>')
        elif typ == "luck_cycle":
            items = "".join(f"<span>{_e(_public(x))}</span>" for x in b.get("items") or [])
            out.append(f'<div class="luck-block"><h3>{_e(_report_label(b.get("title")))}</h3>'
                       f'<div class="luck-cycle">{items}</div></div>')
        elif typ == "reasoning":
            verdict = b.get("verdict") or "中"
            items = "".join(f'<article class="reasoning-item"><header><b>{_e(_public(x["label"]))}</b>'
                            f'<span class="tag {_VERDICT_CLASS.get(x["verdict"], "zhong")}">{_e(x["verdict"])}</span>'
                            f'</header><p>{_e(_public(x["detail"]))}</p></article>'
                            for x in b.get("items") or [])
            notes = "".join(f'<p>{_e(_public(x))}</p>' for x in b.get("notes") or [])
            out.append(f'<section class="reasoning-panel"><div class="reasoning-head"><b>综合结论</b>'
                       f'<span>{_e(verdict)}</span></div><div class="reasoning-items">{items}</div>'
                       f'<div class="reasoning-notes">{notes}</div></section>')
        elif typ == "summary_lead":
            out.append(f'<div class="summary-lead">{_e(_public(b.get("text")))}</div>')
        elif typ == "summary_cards":
            cards = "".join(f'<div class="summary-card"><span class="k">{_e(_report_label(x["label"]))}</span>'
                            f'<span class="v">{_e(_public(x["value"]))}</span></div>'
                            for x in b.get("items") or [])
            out.append(f'<div class="summary-grid">{cards}</div>')
        elif typ == "score_grid":
            cards = "".join(f'<div class="score-card"><header><b>{_e(x["label"])}</b>'
                            f'<span>{_e(x["score"])}</span></header><p>{_e(_public(x["hint"]))}</p></div>'
                            for x in b.get("items") or [])
            out.append(f'<div class="score-grid">{cards}</div>')
        elif typ == "chain":
            steps = "".join(f'<div class="chain-step"><span class="chain-index">{idx:02d}</span>'
                            f'<span class="chain-text">{_e(_public(item))}</span></div>'
                            for idx, item in enumerate(b.get("items") or [], 1))
            out.append(f'<div class="chain-flow">{steps}</div>')
        elif typ == "subheading":
            sub = _public(b.get("text") or "")
            step_mode = bool(re.search(r"今日可行|一小步", sub))
            out.append(_h3(b.get("text"), md=bool(b.get("md")), level=b.get("level") or 3))
        elif typ == "rows":
            rows = "".join(f"<tr><th>{_e(_report_label(r[0]))}</th><td>{_e(_public(r[1]))}</td></tr>"
                           for r in b.get("rows") or [])
            out.append(f'<div class="table-wrap"><table class="source-table kv">{rows}</table></div>')
        elif typ == "matrix":
            rows = b.get("rows") or []
            if not rows:
                continue
            width = max(len(r) for r in rows)
            normalized = [list(r) + [""] * (width - len(r)) for r in rows]
            is_md = b.get("md")
            head_cell = (lambda x: _public(x)) if is_md else (lambda x: _e(_report_label(x)))
            cell = (lambda x: _public(x)) if is_md else (lambda x: _e(_public(x)))
            normalized = _tidy_grid(normalized, _cell_clean)
            width = len(normalized[0])
            head = normalized[0] if b.get("header") else ["项目"] + [f"内容{i}" for i in range(1, width)]
            body = normalized[1:] if b.get("header") else normalized
            hnames = [_cell_clean(x) for x in head]
            # 九宫全量表：十列挤成一排没人读得下去，改成逐宫一行的明细
            if hnames and "宫" in hnames[0] and any("八门" in h or "九星" in h for h in hnames):
                out.append(_palace_rows_html(hnames, body, cell))
                continue
            labels = [_public(re.sub(r"<[^>]+>", "", x)) for x in head]
            cap_text = pending_cap
            pending_cap = ""
            cap_html = f'<caption class="tbl-cap">{_e(cap_text)}</caption>' if cap_text else ""

            # ① 「项/值/说明」这类键值表：不摆表头，直接左侧标签 + 右侧取值
            if head and re.sub(r"<[^>]+>", "", head[0]).strip() in ("#", "№"):
                head = ["序"] + list(head[1:])
            kv_head = [re.sub(r"<[^>]+>", "", x).strip() for x in head]
            # 首列只写「项/项目/字段」的表：表头留空，第一列本来就是一行的名字
            if kv_head and kv_head[0] in ("项", "项目", "字段", "条目"):
                kv_head[0] = ""
                head = [""] + list(head[1:])
            if width == 2 and kv_head[0] in ("项", "项目", "字段", "条目", "指标", "参数", ""):
                trs = "".join(f"<tr><th>{_e(_report_label(r[0]))}</th>"
                              f"<td>{cell(r[1])}</td></tr>" for r in body)
                out.append(f'<div class="table-wrap"><table class="source-table kv">'
                           f'{cap_html}{trs}</table></div>')
                continue
            # ② 「项 | 值 | 说明」三列：同样不摆表头，标签 + 取值 + 补充注
            if width == 3 and kv_head[1] in ("值", "内容", "情况", "盘面值"):
                trs = "".join(f"<tr><th>{_e(_report_label(r[0]))}</th>"
                              f"<td>{cell(r[1])}</td>"
                              f"<td class='kv-note'>{cell(r[2])}</td></tr>" for r in body)
                out.append(f'<div class="table-wrap"><table class="source-table kv three">'
                           f'{cap_html}{trs}</table></div>')
                continue
            # ② 「盘面事实 + 影响 + 说明」：影响列抽成色标，说明整行铺开
            if ("盘面事实" in "".join(kv_head) and "影响" in "".join(kv_head)):
                out.append(_impact_html(kv_head, body, cell, cap_text))
                continue
            # ②b 成课／格局判定表（九宗门等，≥5 行）：判定列抽成色标，紧凑整表
            if any("判定" in h for h in kv_head) and len(body) >= 5:
                out.append(_verdict_grid_html(kv_head, body, cell, cap_text))
                continue
            # ③ 3–5 列、不超过 6 行的小表：逐行卡片（如四路取用、三说并列）
            if 3 <= width <= 5 and 2 <= len(body) <= 6 and \
                    max(len(_cell_clean(x)) for r in body for x in r) <= 34:
                out.append(_field_cards_html(kv_head, body, cell, cap_text))
                continue
            # ④ 判断矩阵 / 评级打分：换成判断行与分值条，不再把表直接贴上来
            sig = "".join(kv_head)
            if "判断项" in sig and "矩阵取值" in sig:
                out.append(_matrix_cards_html(kv_head, body, cell, cap_text))
                continue
            if "维度" in sig and "判分" in sig:
                out.append(_score_bars_html(kv_head, body, cell, cap_text))
                continue
            # ⑤ 其余多列长表：一行一条的记录清单（应期表带时间轴样式）
            #    对照矩阵（六神、旺衰七查）仍用表格：列短、要横向比对，改成一串记录反而难读。
            lens = [len(_cell_clean(x)) for r in body for x in r] or [0]
            longcell = max((len(re.sub(r"<[^>]+>", "", x or "")) for r in body for x in r), default=0)
            avg = sum(lens) / len(lens)
            if longcell > 30 or (width >= 4 and avg >= 9) or "月令旺衰" in sig:
                mode = "tl" if ("日期" in sig and "干支" in sig) else ""
                out.append(_records_html(kv_head, body, cell, cap_text, mode))
                continue
            out.append(_matrix_table_html(kv_head, head, body, head_cell, cell, cap_html))
        elif typ == "list":
            raw_items = b.get("items") or []
            if b.get("md"):
                items = [_public(x) for x in raw_items]
            else:
                items = [_e(_public(x)) for x in raw_items]
            labelled = sum(1 for x in items if _label_of(x)[0]
                           or re.match(r"^\s*<b>[^<>]{1,10}</b>\s*[：:]", x))
            if _is_gloss(items):
                out.append(_gloss_list_html(items))
            elif "避凶" in (ctx + sub):
                rows = "".join(f"<p>{x}</p>" for x in items)
                out.append(f'<div class="plain-list warn">{rows}</div>')
            elif "边界" in (ctx + sub) or "分歧" in (ctx + sub) \
                    or labelled >= max(2, len(items) * 0.6):
                out.append(_def_list_html(items, "bound" if "边界" in (ctx + sub) else ""))
            else:
                out.append(f"<ul>{''.join(f'<li>{x}</li>' for x in items)}</ul>")
        elif typ == "quote":
            verdict = _e(_public(b.get("verdict")))
            out.append(f'<blockquote class="quote"><b>【{verdict}】</b> '
                       f'「{_e(_public(b.get("text")))}」'
                       f'<cite>——《{_e(_public(b.get("book")))}》</cite></blockquote>')
        elif typ == "blockquote":
            # Markdown 底稿的纯引用块：text 已是行内 HTML，换行转 <br>
            txt = (_public(b.get("text")) or "").replace("\n", "<br>")
            out.append(f'<blockquote class="quote md-quote">{txt}</blockquote>')
        elif typ == "code":
            out.append(f'<pre class="source-pre">{_e(_code_text(b.get("text")))}</pre>')
        elif typ in _CHART_RENDER:
            out.append(_CHART_RENDER[typ](b))
        elif typ == "palace_grid":
            out.append(_palace_html(b))
        elif typ == "diagram":
            out.append(_diagram_html(b))
        elif typ == "data":
            out.append(f'<details class="source-data"><summary>校验数据</summary>'
                       f'<pre>{_e(b.get("text"))}</pre></details>')
        else:
            if b.get("md"):
                txt = _public(b.get("text"))
                lone = _LONE_LABEL_RE.match(txt)
                if lone:
                    # 「四路取用：」「逐句白话：」这类只剩标签的段落，给下一块当题头
                    pending_cap = lone.group(1)
                    continue
                if step_mode:
                    out.append(f'<div class="step-line">{txt}</div>')
                    step_mode = False
                    continue
                grade = _grade_html(txt)
                cert = None if grade else _cert_html(txt)
                out.append(grade or cert or _plain_talk_html(txt) or _why_html(txt)
                           or _step_html(txt) or _point_html(txt)
                           or f'<p class="source-p">{txt}</p>')
            else:
                out.append(f'<p class="source-p">{_e(_public(b.get("text")))}</p>')
    if pending_cap:
        out.append(f'<p class="tbl-cap">{_e(pending_cap)}</p>')
    return "".join(out)



# ==================== 盘图嵌入 ====================

# 术法 → (htmlpan 函数名, 取参函数)。只收 htmlpan 已有盘图的术；其余返回 None。
_PAN_FUNCS = {
    "梅花": ("meihua_html", lambda pan: (pan,)),
    "六爻": ("liuyao_html", lambda pan: (pan.get("装卦") or {}, pan.get("本卦"),
                                     pan.get("变卦"), pan.get("动爻") or [])),
    "奇门": ("qimen_html", lambda pan: (pan.get("時家奇門") or pan.get("时家奇门") or {},)),
    "大六壬": ("liuren_html", lambda pan: (pan,)),
    "小六壬": ("xiaoliuren_html", lambda pan: (pan,)),
    "金口诀": ("jinkoujue_html", lambda pan: (pan,)),
    "七政四余": ("qizheng_html", lambda pan: (pan,)),
    "择日": ("zeri_html", lambda pan: (pan,)),
    "风水": ("fengshui_html", lambda pan: (pan,)),
    "太乙": ("taiyi_html", lambda pan: (pan,)),
    "紫微": ("zhiwei_html", lambda pan: (pan,)),
}

_MD_PAN_NOTE = "> 盘图见同目录 HTML 版（Markdown 不支持内联 SVG）。"


def _scoped_css():
    """把 htmlpan 的样式限定在 .pan-diagram 内，避免污染报告自身样式。"""
    try:
        from util import htmlpan
    except Exception:  # noqa: BLE001
        return ""
    css = htmlpan._CSS
    css = re.sub(r"\*\s*\{[^}]*\}", "", css)
    css = re.sub(r"(?:^|\n)\s*body\s*\{[^}]*\}", "\n", css)
    css = re.sub(r"(?:^|\n)\s*\.wrap\s*\{[^}]*\}", "\n", css)

    def fix(m):
        sel, body = m.group(1), m.group(2)
        parts = [".pan-diagram " + s.strip() for s in sel.split(",") if s.strip()]
        return ",\n".join(parts) + "{" + body + "}"

    return re.sub(r"([^{}]+)\{([^{}]*)\}", fix, css)


def _body_inner(html_text):
    """从 htmlpan 整页里取出 body 内容，去掉自己的标题与页脚。"""
    m = re.search(r"<body[^>]*>(.*)</body>", html_text, re.S)
    inner = m.group(1) if m else html_text
    inner = re.sub(r"<h1[^>]*>.*?</h1>", "", inner, flags=re.S)
    inner = re.sub(r'<div class="sub">本盘由.*?</div>', "", inner, flags=re.S)
    return inner.strip()


def _bazi_diagram(pan):
    """八字盘图：从盘面「元信息.公历」重建 EightChar（不重算命理，只重建图表对象）。"""
    import datetime as _d
    meta = pan.get("元信息") or {}
    gong = str(meta.get("公历") or "")
    if not gong:
        return None
    dt = _d.datetime.strptime(gong, "%Y-%m-%d %H:%M:%S")
    from lunar_python import Solar
    ec = Solar.fromYmdHms(dt.year, dt.month, dt.day, dt.hour, dt.minute,
                          dt.second).getLunar().getEightChar()
    gender = 1 if str(meta.get("性别") or "男").startswith("男") else 0
    from util import htmlpan
    import contextlib
    import io
    import tempfile
    path = os.path.join(tempfile.mkdtemp(prefix="yaohu_pan_"), "bazi.html")
    with contextlib.redirect_stdout(io.StringIO()):
        htmlpan.bazi_html(ec, gender, path)
    with open(path, encoding="utf-8") as f:
        return _body_inner(f.read())


def pan_diagram(shufa, pan):
    """生成某术的盘图片段。返回 {"html", "css"}；无对应盘图时返回 None（不臆造）。"""
    if not isinstance(pan, dict):
        return None
    if shufa == "八字":
        try:
            inner = _bazi_diagram(pan)
        except Exception:  # noqa: BLE001
            inner = None
        return {"html": inner, "css": _scoped_css()} if inner else None

    spec = _PAN_FUNCS.get(shufa)
    if not spec:
        return None
    fname, getargs = spec
    try:
        from util import htmlpan
        import contextlib
        import io
        import tempfile
        fn = getattr(htmlpan, fname)
        path = os.path.join(tempfile.mkdtemp(prefix="yaohu_pan_"), "pan.html")
        with contextlib.redirect_stdout(io.StringIO()):
            fn(*getargs(pan), path)
        with open(path, encoding="utf-8") as f:
            html_text = f.read()
        inner = _body_inner(html_text)
        if not inner:
            return None
        return {"html": inner, "css": _scoped_css()}
    except Exception:  # noqa: BLE001
        return None


# ==================== Markdown ====================

_CN_NUM = ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十",
           "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八",
           "十九", "二十", "二十一", "二十二"]


def to_md(doc):
    L = []
    L.append(f"# {doc['title']}\n")
    meta = doc["meta"]
    digest = _reading_digest(doc)
    order = ["方法", "占期", "问事", "生成时间", "综合结论"]
    rows = []
    for k in order:
        value = digest.get("cover") if k == "综合结论" and digest.get("cover") else meta.get(k)
        if value:
            rows.append(f"| {k} | {value} |")
    if rows:
        L.append("| 项 | 内容 |\n|---|---|")
        L.extend(rows)
        L.append("")
    essence = [x for x in (meta.get("盘眼") or [])
               if isinstance(x, dict) and x.get("label") and x.get("value")]
    if essence:
        L.append("**盘眼**：" + "；".join(
            f"{_public(x['label'])}＝{_public(x['value'])}" for x in essence[:5]) + "\n")

    n = [0]

    def sec(title):
        """段落序号自增：新增投资占验的矩阵/逐窗/术法段后，后面的序号自动顺延。"""
        n[0] += 1
        cn = _CN_NUM[n[0] - 1] if n[0] <= len(_CN_NUM) else str(n[0])
        L.append(f"## {cn}、{title}\n")

    it = doc.get("intro")
    source = doc.get("source_sections") or []
    source_roles = {s.get("role") for s in source}
    source_has_step = any(re.search(r"今日可行|一小步", (s.get("title") or "") + " " + " ".join(
        b.get("text") or "" for b in (s.get("blocks") or []) if b.get("type") == "subheading"))
        for s in source)
    if it:
        sec("投资占卜（白话版）")
        if it["lead"]:
            L.append(it["lead"] + "\n")
        for b in it["blocks"]:
            L.append(f"### {b['h']}\n")
            L.append(b["p"] + "\n")
        if it["table"]:
            L.append("| 术法 | 它像什么 | 管哪几档 |")
            L.append("|---|---|---|")
            for x in it["table"]:
                L.append(f"| {x['术']} | {x['白话']} | {x['档']} |")
            L.append("")
        if it["howto"]:
            L.append("**怎么读这份报告**\n")
            for i, x in enumerate(it["howto"], 1):
                L.append(f"{i}. {x}")
            L.append("")

    if doc["facts"] and not source:
        sec("盘面事实")
        L.append("| 字段 | 值 |\n|---|---|")
        for f in doc["facts"]:
            L.append(f"| {f['name']} | {f['value']} |")
        if doc.get("diagram"):
            L.append("")
            L.append(_MD_PAN_NOTE)
        L.append("")

    if doc.get("highlights") and not source:
        sec("三句话看懂")
        for i, x in enumerate(doc["highlights"], 1):
            L.append(f"{i}. {x}")
        L.append("")

    extra = doc.get("extra_sections") or []
    used_extra = set()
    for source_sec in source:
        _st = _source_title(source_sec)
        sec(_head_plain(_st))
        L.append(_source_blocks_md(source_sec.get("blocks")))
        if source_sec.get("role") == "facts" and doc.get("diagram"):
            L.extend(["", _MD_PAN_NOTE])
        L.append("")
        for _i, _ex in enumerate(extra):
            if _i in used_extra:
                continue
            if _ex.get("after") and _ex["after"] in _st:
                sec(_ex["title"])
                L.append(str(_ex["body"]).strip())
                L.append("")
                used_extra.add(_i)
    for _i, _ex in enumerate(extra):
        if _i not in used_extra:
            sec(_ex["title"])
            L.append(str(_ex["body"]).strip())
            L.append("")

    mt = doc.get("matrix")
    if mt:
        sec("时间窗矩阵")
        if mt["note"]:
            L.append(mt["note"] + "\n")
        L.append("| " + " | ".join(_MATRIX_COLS) + " |")
        L.append("|" + "---|" * len(_MATRIX_COLS))
        for r in mt["rows"]:
            d = r["方向"] + ("（降级）" if r["降级"] else "")
            L.append(f"| {r['档']} | {d} | {r['评级']}·{r['强度']} | {r['置信']} | {r['节点']} |")
        L.append("")
        sec("逐窗解读")
        for r in mt["rows"]:
            L.append(f"### {r['档']}：{r['方向']}（{r['评级']} · 强度{r['强度']} · 置信{r['置信']}）")
            L.append("")
            if r["断"]:
                L.append(r["断"])
                L.append("")
            for x in r["术断"]:
                L.append(f"- **{x['术']}**（{x['方向']}）：{x['依据']}")
            if r["六爻"] or r["梅花"]:
                L.append(f"- 卦象：六爻 {r['六爻']}；梅花 {r['梅花']}")
            if r["数据"]:
                L.append(f"- 事实对照：{r['数据']}")
            if r["白话"]:
                L.append(f"- 白话：{r['白话']}")
            L.append("")

    if doc.get("shijia"):
        sec("时家五术（分工与断语）")
        L.append("| 术法 | 负责档位 | 盘 | 方向 | 断语 |")
        L.append("|---|---|---|---|---|")
        for s in doc["shijia"]:
            L.append(f"| {s['术']} | {s['覆盖']} | {s['盘']} | {s['方向']} | {s['断']} |")
        L.append("")
        for s in doc["shijia"]:
            if s["角色"]:
                L.append(f"- **{s['术']}**：{s['角色']}")
        L.append("")

    if doc.get("terms"):
        sec("术语小抄")
        L.append("| 术语 | 白话解释 | 本盘取值 |")
        L.append("|---|---|---|")
        for t in doc["terms"]:
            L.append(f"| {t['词']} | {t['义']} | {t['盘'] or '—'} |")
        L.append("")

    if "quotes" not in source_roles:
        sec("原文依据")
        if doc["quotes"]:
            for q in doc["quotes"]:
                if q["quote"]:
                    L.append(f"- 「{q['quote']}」——{q['book']}")
                else:
                    L.append(f"- 出处：{q['book']}（未附原句，按书名回查）")
        else:
            L.append("- 本次断语依断法规则推演，未直接引用典籍原句。")
        L.append("")

    if doc["segments"] and not source:
        sec("分段推理")
        for s in doc["segments"]:
            L.append(f"- **{s['name']}（{s['verdict']}）**：{s['detail']}")
        L.append("")

    if not source:
        sec("断语与依据")
        for i, c in enumerate(doc["claims"], 1):
            L.append(f"{i}. {c['text']}")
            L.append(f"   - 依据：{c['evidence']}　置信度：{c['confidence']}")
        if doc["conflict"]:
            L.append("\n> ⚠ 两法结论相反，已降级为「信号冲突，仅供参考」。")
        L.append("")

    if "timing" not in source_roles:
        sec("应期")
        L.append(doc["timing"] + (f"（{doc['timing_note']}）" if doc["timing_note"] else ""))
        L.append("")

    if doc.get("buy") or doc.get("holding"):
        sec("该不该买（口径拆解）")
        if doc.get("buy"):
            L.append("术数能回答的：\n")
            for x in doc["buy"]["能回答"]:
                L.append(f"- {x}")
            L.append("")
            if doc["buy"]["不能回答"]:
                L.append(f"> ⚠ 术数不能回答的：{doc['buy']['不能回答']}\n")
        if doc.get("holding"):
            L.append(f"- **适配持有期**：{doc['holding'].get('适配', '—')}")
            L.append(f"- **不宜**：{doc['holding'].get('不宜', '—')}")
            L.append("")

    if "actions" not in source_roles:
        sec("趋吉避凶")
        L.append(f"- 趋吉：{doc['qu'] or '—'}")
        L.append(f"- 避凶：{doc['bi'] or '—'}")
        L.append("")

    if "baihua" not in source_roles:
        sec("白话解读")
        L.append(f"- 术语解读：{doc['shuyu'] or '—'}")
        L.append(f"- 问事解读：{doc['wenshi'] or '—'}")
        L.append("")

    if doc.get("limitation"):
        sec("边界（不得往哪推断）")
        L.append(doc["limitation"])
        L.append("")

    if doc["step"] and not source_has_step:
        sec("今日可行的一小步")
        L.append(doc["step"])
        L.append("")

    if digest.get("lead"):
        sec("结论总结")
        L.append(digest["lead"] + "\n")
        for p in digest.get("points") or []:
            L.append(f"- **{p['label']}**：{p['text']}")
        if digest.get("points"):
            L.append("")
        for key, label in (("timing", "时间"), ("action", "行动"), ("boundary", "边界")):
            if digest.get(key):
                L.append(f"**{label}**：{digest[key]}\n")

    if not any("免责" in (s.get("title") or "") for s in source):
        sec("免责声明")
    L.append(f"> {doc['disclaimer']}")
    L.append("")

    if doc.get("raw") and not source:
        L.append("## 附录：原始分析（校验信息）\n")
        L.append("> 本节保留**未降噪**的原始字段与证据定位，供复核；对外正文以上文为准，内容一字未删。\n")
        for f in doc["raw"].get("facts") or []:
            if isinstance(f, dict):
                L.append(f"- {f.get('name', '')}：{f.get('value', '')}")
        L.append("")
        for i, c in enumerate(doc["raw"].get("claims") or [], 1):
            if not isinstance(c, dict):
                continue
            L.append(f"{i}. {c.get('text', '')}")
            evs = []
            for ev in c.get("evidence") or []:
                if isinstance(ev, dict):
                    q = f"（quote={ev['quote']}）" if ev.get("quote") else ""
                    evs.append(f"{ev.get('type')}:{ev.get('ref')}{q}")
            if evs:
                L.append("   - 证据：" + "；".join(evs))
            L.append(f"   - 置信度：{c.get('confidence', '')}")
        L.append("")
        mx = doc["raw"].get("matrix") or {}
        if isinstance(mx, dict) and mx.get("windows"):
            L.append("### 附录·时间窗矩阵原始字段\n")
            for w in mx["windows"]:
                if not isinstance(w, dict):
                    continue
                L.append(f"- {w.get('档', '')}：方向 {w.get('方向', '')}｜评级 {w.get('评级', '')}"
                         f"｜强度 {w.get('强度', '')}｜置信 {w.get('置信', '')}"
                         f"｜节点 {w.get('节点', '')}")
            L.append("")
    return "\n".join(L)



# ==================== HTML ====================

_CSS = """:root{--ink:#1F2A37;--ink2:#3A4753;--muted:#6B7885;--faint:#9AA3AC;
--line:#E6DFD0;--line2:#D3C9B6;--fox:#E8833A;--fox-deep:#C9641E;--fox-soft:#FBEBDD;
--jade:#9DD3BE;--jade-deep:#2F7F6B;--jade-soft:#EEF7F2;--cinnabar:#C0392B;
--paper:#FDFBF6;--paper-deep:#F7F2E7;--card:#FFFFFF;--drop:#EFE6D6;
--good:#2F7F6B;--bad:#C0392B;
--serif:"Source Han Serif SC","Noto Serif SC","Songti SC","STSong",SimSun,serif;
--sans:"Source Han Sans SC","Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif;
--num:"JetBrains Mono","SF Mono",ui-monospace,Consolas,monospace;}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:#EDE7DB;color:var(--ink);font:10pt/1.9 var(--sans);
-webkit-font-smoothing:antialiased;font-feature-settings:"tnum" 1,"pnum" 1;counter-reset:sec;}
.page{width:210mm;min-height:297mm;margin:0 auto 10mm;position:relative;padding:18mm 17mm 20mm;
background:var(--paper);
background-image:radial-gradient(rgba(31,42,55,.032) 1px,transparent 1px);
background-size:3.6mm 3.6mm;
box-shadow:0 14px 38px rgba(20,31,42,.12);}
@media screen and (max-width:900px){.page{width:100%;min-height:0;padding:20px 16px 32px;
background-size:3mm 3mm;box-shadow:0 6px 18px rgba(20,31,42,.10)}}
.cover{border-bottom:1.4pt dotted var(--line2);padding-bottom:9mm;margin-bottom:8mm}
.cover .top{display:flex;align-items:center;justify-content:space-between;gap:6mm}
.logo{display:flex;align-items:center;gap:3mm}
.logo-mark{width:28mm;height:28mm;flex:0 0 28mm;overflow:visible;background:transparent}
.logo-mark img{display:block;width:100%;height:100%;object-fit:contain;mix-blend-mode:multiply}
.logo-word .bw{font-family:var(--serif);font-size:15.5pt;font-weight:700;letter-spacing:.22em;line-height:1.05}
.logo-word .bs{font-size:6.4pt;color:var(--fox-deep);letter-spacing:.3em;margin-top:1.4mm;font-weight:600}
.logo-seal{width:7.6mm;height:7.6mm;flex:0 0 7.6mm;margin-left:1mm}
.chip{font-size:7.2pt;letter-spacing:.2em;color:var(--ink2);border:1pt solid var(--ink);
background:#fff;padding:1.6mm 4mm;border-radius:20mm;white-space:nowrap;
box-shadow:1mm 1mm 0 var(--drop);font-weight:600}
.ck{display:inline-block;font-size:7.4pt;letter-spacing:.34em;color:var(--fox-deep);
font-weight:700;margin-top:11mm;background:var(--fox-soft);padding:1.2mm 3.2mm;border-radius:20mm}
h1{font-family:var(--serif);font-weight:700;font-size:29pt;line-height:1.26;
margin:5mm 0 0;letter-spacing:-.01em;color:var(--ink);text-wrap:balance}
.rule{width:36mm;height:3.4mm;margin:4.6mm 0 4.2mm;
background:url("data:image/svg+xml;charset=utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 12' preserveAspectRatio='none'%3E%3Cpath d='M3 8.5 Q 21 2.5 39 7.5 T 75 7.5 T 111 7.5 T 147 7.5 T 183 7.5' fill='none' stroke='%23E8833A' stroke-width='4' stroke-linecap='round'/%3E%3C/svg%3E")
left center/100% 100% no-repeat}
.sub{font-size:12.5pt;line-height:1.65;color:var(--ink2);font-weight:600;
font-family:var(--serif)}
.stand{font-size:9.4pt;line-height:1.95;color:var(--muted);margin:3.4mm 0 0;max-width:150mm}
/* 封面 KPI：结论独占一行（一句话直读），其余三项并排做小卡 */
.kpis{display:grid;gap:3mm;margin-top:8mm}
.kpi-main{background:linear-gradient(180deg,#fff 0%,var(--fox-soft) 100%);
border:1pt solid var(--ink);border-radius:3mm;padding:3.6mm 4.2mm 3.4mm;
box-shadow:1.6mm 1.6mm 0 var(--drop)}
.kpi-main .l{font-size:7.4pt;color:var(--fox-deep);letter-spacing:.16em;font-weight:700}
.kpi-main .v{font-family:var(--serif);font-size:11.4pt;font-weight:700;line-height:1.8;
color:var(--ink);margin:1.4mm 0 0;letter-spacing:.01em;text-wrap:pretty}
.kpi-row{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm}
.kpi{background:var(--card);border:1pt solid var(--line2);border-radius:3mm;
padding:2.8mm 3.4mm 2.6mm;box-shadow:1.2mm 1.2mm 0 var(--drop)}
.kpi .l{font-size:7pt;color:var(--muted);letter-spacing:.14em;font-weight:700}
.kpi .v{font-family:var(--serif);font-size:10.6pt;font-weight:700;line-height:1.4;
margin-top:1mm;overflow-wrap:anywhere}
.kpi .s{font-size:6.8pt;color:var(--faint);margin-top:.8mm;line-height:1.5}
/* 封面下的报告要素条：替掉原来那张「方法/占期/生成时间」裸表 */
.meta-strip{display:flex;flex-wrap:wrap;gap:1.6mm 5mm;margin:0 0 2mm;padding-bottom:1mm;
border-bottom:1.2pt dotted var(--line2);font-size:8.2pt;color:var(--ink2)}
.meta-strip span{display:flex;align-items:baseline;gap:1.6mm}
.meta-strip i{font-style:normal;font-size:6.8pt;letter-spacing:.14em;color:var(--faint)}
h2{counter-increment:sec;display:flex;align-items:center;gap:3mm;margin:10mm 0 4mm;
font-family:var(--serif);font-size:14.5pt;font-weight:700;letter-spacing:.02em;color:var(--ink)}
h2::before{content:counter(sec,decimal-leading-zero);display:inline-flex;align-items:center;
justify-content:center;width:8.4mm;height:8.4mm;flex:0 0 8.4mm;border-radius:50%;
background:var(--fox);color:#fff;font-family:var(--serif);font-size:8.6pt;font-weight:700;
letter-spacing:.02em;box-shadow:1mm 1mm 0 rgba(232,131,58,.22)}
h2::after{content:"";flex:1 1 auto;border-top:1.4pt dotted var(--line2);margin-left:1mm}
h2 .h2-sub{font-family:var(--sans);font-size:8.2pt;font-weight:600;color:var(--muted);
letter-spacing:.02em;align-self:flex-end;padding-bottom:1.5mm;flex:0 1 auto}
table{width:100%;border-collapse:separate;border-spacing:0;font-size:9.2pt;margin:2mm 0 4mm;
background:var(--card);border:1pt solid var(--line2);border-radius:2.6mm;overflow:hidden;
box-shadow:1.4mm 1.4mm 0 var(--drop)}
th,td{padding:2.5mm 3.4mm;text-align:left;vertical-align:top;border-bottom:1pt dotted var(--line2)}
th{width:22%;color:var(--fox-deep);font-weight:700;letter-spacing:.06em;background:var(--fox-soft)}
tr:last-child th,tr:last-child td{border-bottom:0}
ol,ul{margin:2mm 0 4mm;padding-left:6mm}
li{margin:2.6mm 0}
p{margin:0 0 3mm}
.ev{color:var(--muted);font-size:8.6pt}
.card{position:relative;background:var(--card);border:1pt solid var(--line2);
border-radius:2.6mm;padding:3.6mm 4.2mm 3.2mm 13mm;margin:0 0 3.4mm;font-size:9.6pt;
line-height:1.9;color:var(--ink);box-shadow:1.4mm 1.4mm 0 var(--drop)}
.card>b:first-child{position:absolute;left:3.6mm;top:3.4mm;width:6.6mm;height:6.6mm;
border-radius:50%;background:var(--jade);color:var(--ink);font-family:var(--serif);
font-size:9pt;font-weight:700;line-height:1;display:flex;align-items:center;justify-content:center}
.card .ev{display:block;margin-top:1.4mm}
.seg{padding:3mm 0;border-bottom:1pt dotted var(--line2);color:var(--ink2);
font-size:9.6pt;line-height:1.9}
.seg b{font-family:var(--serif);font-size:10.6pt;font-weight:700;color:var(--ink);
margin-right:2.4mm}
.seg .ev{display:block;margin-top:1.2mm}
.tag{display:inline-block;font-size:7.2pt;letter-spacing:.12em;padding:.7mm 2.6mm;
border-radius:10mm;border:.8pt solid currentColor;background:#fff;vertical-align:.5mm}
.ji{color:var(--jade-deep)}.xiong{color:var(--cinnabar)}.zhong{color:var(--muted)}
blockquote.quote{margin:3.6mm 0;padding:4mm 5.4mm;background:var(--card);
border:1pt solid var(--line2);border-left:3.4pt solid var(--fox);border-radius:0 2.6mm 2.6mm 0;
font-size:10.4pt;line-height:2;color:var(--ink);font-family:var(--serif);
box-shadow:1.4mm 1.4mm 0 var(--drop)}
blockquote.quote cite{display:block;margin-top:2.2mm;color:var(--faint);font-size:7.8pt;
font-style:normal;font-family:var(--sans);letter-spacing:.08em;text-align:right}
.warn{border:1pt solid #E3BAB1;background:#FDF1EE;color:#8C2F22;padding:3.2mm 4mm;
margin:3mm 0;font-size:9.2pt;border-radius:2mm}
.step{background:var(--jade-soft);border:1pt dashed var(--jade-deep);border-radius:2.6mm;
padding:3.6mm 4.2mm;margin:3mm 0;font-size:9.8pt;line-height:1.95}
.pan-diagram{margin:2mm 0 4mm}
/* —— 时间窗矩阵 / 逐窗解读（投资占验）——
   5 列表格用固定布局 + 百分比列宽，窄屏只收字号不横滑；逐窗卡片不拆结构。 */
table.matrix{table-layout:fixed}
table.matrix thead th{width:auto;background:var(--fox-soft);color:var(--fox-deep);
font-size:8.2pt;padding:2mm 2.4mm;text-align:left;letter-spacing:.04em}
table.matrix thead th:first-child{width:21%}
table.matrix thead th:nth-child(2){width:25%}
table.matrix thead th:nth-child(3){width:23%}
table.matrix thead th:nth-child(4){width:12%}
table.matrix thead th:nth-child(5){width:19%}
table.matrix tbody th{width:21%;background:var(--card);color:var(--ink);
font-family:var(--serif);font-size:10pt;font-weight:700}
table.matrix td{font-size:9pt;padding:2.2mm 2.4mm}
table.matrix .tag{margin:0}
/* 窄屏两行式清单：宽屏不显示，≤760px 时顶替表格 */
.matrix-m{display:none}
.matrix-m .mrow{display:flex;flex-wrap:wrap;align-items:center;gap:1.6mm;
padding:2.4mm 0;border-top:1pt solid var(--line2)}
.matrix-m .mrow:first-child{border-top:0}
.matrix-m b{font-family:var(--serif);font-size:11pt;min-width:17mm}
.matrix-m .meta{flex:1 0 100%;color:var(--ink2);font-size:8.2pt;line-height:1.7}
.win{background:var(--card);border:1pt solid var(--line2);border-radius:2.6mm;
padding:3.4mm 4mm;margin:0 0 3mm;box-shadow:1.4mm 1.4mm 0 var(--drop);
font-size:9.6pt;line-height:1.9}
.win-h{display:flex;flex-wrap:wrap;align-items:center;gap:2mm;margin-bottom:1.6mm}
.win-h b{font-family:var(--serif);font-size:12pt;font-weight:700}
.win-h .ev{margin-left:auto;font-size:8pt}
.win p{margin:0 0 1.6mm}
.win-l{margin:1mm 0 0;padding-left:4.6mm}
.win-l li{margin:1.4mm 0;color:var(--ink2)}
.win .bh{margin:2mm 0 0;padding-top:2mm;border-top:1pt dotted var(--line2);
color:var(--fox-deep);font-size:9.2pt}
.buy-ok{margin:1mm 0 3mm}
/* 「三句话看懂」：与白话章引导句同一套视觉语言，但更紧凑 */
.hl{background:var(--fox-soft);border:1pt solid var(--line2);border-left:2.4mm solid var(--fox);
border-radius:1.6mm;padding:2mm 4mm;box-shadow:1.4mm 1.4mm 0 var(--drop)}
.hl .buy-ok{margin:0;padding-left:5mm}
.hl li{margin:1.6mm 0;font-size:9.8pt;line-height:1.9}
/* 原术解析后的报告章节：所有表格沿用统一报告组件 */
.source-table th{width:24%}
.source-table td{line-height:1.85;overflow-wrap:anywhere}
/* 报告表格：宽表不再挤成一条缝——内容自适应列宽 + 斑马纹 + 横滚兜底 */
.table-wrap{margin:2mm 0 4.4mm;max-width:100%;overflow-x:auto}
.table-wrap>table{margin:0}
table.source-table.kv th{width:24%}
table.source-table.grid{table-layout:auto}
table.source-table.grid thead th{width:auto;font-size:8.2pt;padding:2.2mm 2.6mm;letter-spacing:.04em}
table.source-table.grid td{padding:2.2mm 2.6mm;line-height:1.8;word-break:break-word}
table.source-table.dense{font-size:8pt}
table.source-table.dense thead th{font-size:7.4pt;padding:1.8mm 2mm}
table.source-table.dense td{font-size:7.8pt;padding:1.8mm 2mm;line-height:1.7}
table.source-table tbody tr:nth-child(even){background:rgba(232,131,58,.045)}
table.source-table.grid tbody td:first-child{font-weight:600;color:var(--ink)}
table.source-table.kv{border-top:0}
table.source-table.kv tr+tr{border-top:1pt dotted var(--line)}
table.source-table.kv th{width:26%;text-align:left;vertical-align:top;font-size:8pt;
font-weight:700;color:var(--fox-deep);background:transparent;border:0;padding:2.2mm 3mm}
table.source-table.kv td{border:0;padding:2.2mm 3mm}
table.source-table.kv .kv-note{color:var(--muted);font-size:8.2pt;line-height:1.7}
/* 盘面卡：字符画不再裸露成一块灰底文本框，而是有题头、有注脚的「盘」 */
figure.pan-card{margin:2.4mm 0 5mm;background:var(--card);border:1pt solid var(--ink);
border-radius:2.8mm;box-shadow:1.6mm 1.6mm 0 var(--drop);overflow:hidden}
figure.pan-card .pan-cap{padding:2.4mm 3.4mm;border-bottom:1pt solid var(--line2);
background:var(--fox-soft);font-family:var(--serif);font-size:9.8pt;font-weight:700;
color:var(--fox-deep);letter-spacing:.06em}
figure.pan-card .pan-art{margin:0;padding:3.2mm 4mm;overflow-x:auto;white-space:pre;
background:var(--paper);border:0;border-radius:0;box-shadow:none;color:var(--ink);
font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"Courier New",monospace;
font-size:8pt;line-height:1.62}
figure.pan-card .pan-foot{display:flex;flex-wrap:wrap;align-items:baseline;
gap:1.6mm 2.2mm;padding:2.4mm 3.4mm;border-top:1pt dotted var(--line2);
background:var(--paper-deep)}
figure.pan-card .pan-foot span{font-size:7.6pt;color:var(--ink2);background:var(--card);
border:1pt solid var(--line);border-radius:10mm;padding:.5mm 2.2mm}
figure.pan-card .pan-foot span.plain{flex:1 0 100%;border:0;background:transparent;
padding:0;font-size:7.4pt;color:var(--muted);line-height:1.7}
/* 九宫格：宫名/门/星/神/天地盘干/四害各归其位，吉门绿、凶门赤、四害加标 */
.palace-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.4mm;
padding:3mm;background:var(--paper)}
.palace{min-width:0;padding:2.6mm 2.8mm 2.4mm;background:var(--card);
border:1pt solid var(--line2);border-left:2.2pt solid var(--line2);border-radius:1.6mm}
.palace.ji{border-left-color:var(--jade-deep);background:var(--jade-soft)}
.palace.xiong{border-left-color:var(--cinnabar);background:#FDF2EF}
.palace .p-name{font-size:7pt;letter-spacing:.16em;color:var(--muted)}
.palace .p-gate{font-family:var(--serif);font-size:12.6pt;font-weight:700;line-height:1.3;
color:var(--ink);margin-top:.4mm}
.palace.ji .p-gate{color:var(--jade-deep)}
.palace.xiong .p-gate{color:var(--cinnabar)}
.palace .p-star{font-size:9pt;font-weight:600;color:var(--ink2);margin-top:.3mm}
.palace .p-god{font-size:7.4pt;color:var(--muted);margin-top:.3mm}
.palace .p-gan{display:flex;align-items:center;gap:.8mm;margin-top:1.2mm;
font-family:var(--num);font-size:9pt;line-height:1.4}
.palace .p-gan b{color:var(--fox-deep);font-weight:700}
.palace .p-gan i{font-style:normal;color:var(--jade-deep);font-weight:700}
.palace .p-gan em{font-style:normal;color:var(--faint);font-size:7.4pt}
.palace .p-mark{margin-top:.8mm;font-size:7.2pt;color:var(--cinnabar);letter-spacing:.06em}
.palace .p-x{font-size:7.6pt;color:var(--ink2);line-height:1.6}
/* 九宫明细：十列硬表改成「一宫一行」，读者按宫看，而不是按字段横向找 */
.palace-detail{margin:2mm 0 4.4mm;border:1pt solid var(--line2);border-radius:2.2mm;
overflow:hidden;background:var(--card)}
.pd-row{display:grid;grid-template-columns:15mm minmax(0,1fr);gap:3mm;
padding:2.2mm 3mm;border-top:1pt solid var(--line)}
.pd-row:first-child{border-top:0}
.pd-row:nth-child(even){background:rgba(232,131,58,.03)}
.pd-row.ji{border-left:2pt solid var(--jade-deep)}
.pd-row.xiong{border-left:2pt solid var(--cinnabar)}
.pd-head{display:flex;flex-direction:column;gap:.8mm;padding-right:2mm;
border-right:1pt dotted var(--line2)}
.pd-head b{font-family:var(--serif);font-size:10.8pt;color:var(--ink);letter-spacing:.02em}
.pd-head span{font-size:6.8pt;color:var(--muted);letter-spacing:.12em}
.pd-body{min-width:0}
.pd-line{display:flex;flex-wrap:wrap;align-items:baseline;gap:.5mm 1.6mm;
font-size:8.4pt;line-height:1.72;color:var(--ink2)}
.pd-k{font-size:6.8pt;color:var(--faint);letter-spacing:.08em}
.pd-v{font-weight:600;color:var(--ink)}
.pd-bad{color:var(--cinnabar);font-weight:600}
/* 表格小题头：底稿里「四路取用：」这类只剩标签的段落 */
.tbl-cap{margin:2mm 0 1.2mm;padding-left:2.2mm;border-left:2.4pt solid var(--fox);
font-size:8.4pt;font-weight:700;color:var(--fox-deep);letter-spacing:.05em;line-height:1.6}
/* 正文导语块：术语解读 / 白话 / 落到你身上 / 反例 各有位置与颜色，不再混成一段 */
.source-p.point{position:relative;padding-left:23mm;margin:0 0 3.4mm}
.source-p.point .p-label{position:absolute;left:0;top:1.1mm;width:20mm;text-align:center;
font-size:7pt;font-weight:700;letter-spacing:.04em;color:var(--fox-deep);
background:var(--fox-soft);border-radius:1mm;padding:.6mm 0}
.source-p.point[data-k*="白话"] .p-label{color:var(--jade-deep);background:var(--jade-soft)}
.source-p.point[data-k*="反例"] .p-label{color:var(--cinnabar);background:#FDF1EE}
.source-p.point[data-k*="落到你"] .p-label{color:#8A5A2B;background:#FAF0E2}
.source-p.point[data-k*="依据"] .p-label,
.source-p.point[data-k*="怎么读"] .p-label{color:var(--ink2);background:var(--paper-deep)}
/* 子标题：把「1.2」这类机器序号做成序号块，标题本体单独成行 */
.source-sub{display:flex;align-items:baseline;gap:2mm;margin:4mm 0 1.6mm;
color:var(--ink);font-family:var(--serif);font-size:10.6pt;font-weight:700;line-height:1.7}
.source-sub .h3-n{flex:0 0 auto;font-family:var(--num);font-size:7.4pt;font-weight:700;
color:var(--fox-deep);background:var(--fox-soft);border-radius:1mm;padding:.4mm 1.6mm;
letter-spacing:.02em}
.source-sub .h3-t{flex:1 1 auto;min-width:0}
.source-sub .h3-s{flex:0 1 auto;font-family:var(--sans);font-size:7.8pt;font-weight:600;
color:var(--muted);letter-spacing:.01em;padding-bottom:.6mm}
h4.source-sub2{margin:3.2mm 0 1.2mm;padding-left:2.4mm;border-left:2pt solid var(--fox);
font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink2);line-height:1.75}
.source-p{font-size:9.6pt;line-height:1.95;color:var(--ink2)}
/* 盘面字符画：等宽、可横滑，绝不裁切 */
.source-pre{margin:2.4mm 0 4mm;padding:3mm 3.4mm;background:var(--card);
border:1pt solid var(--line2);border-radius:2.6mm;overflow-x:auto;
font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"Courier New",monospace;
font-size:7.6pt;line-height:1.5;color:var(--ink2);white-space:pre}
.source-data{margin:2mm 0 4mm}
.source-data pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:7.8pt;line-height:1.7}
/* 语义报告组件：同一类信息拥有自己的信息层级，而非统一退化为段落 */
.meta-grid{display:grid;grid-template-columns:2fr 1.4fr .6fr;gap:2mm;margin:2mm 0 4mm}
.meta-cell{padding:2.6mm 3mm;background:var(--paper-deep);border-top:1.5pt solid var(--fox)}
.meta-cell .k,.summary-card .k{display:block;font-size:7.2pt;letter-spacing:.12em;color:var(--muted);margin-bottom:1mm}
.meta-cell .v{font-size:9.2pt;line-height:1.6;color:var(--ink)}
.natal-chart{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));margin:3mm 0 5mm;
border:1px solid var(--ink);background:var(--ink);box-shadow:1.6mm 1.6mm 0 var(--drop)}
.natal-pillar{min-width:0;padding:3mm 2mm;background:var(--paper);text-align:center}
.natal-pillar+.natal-pillar{border-left:1px solid var(--line)}
.natal-pillar .pillar-label{font-size:7.2pt;letter-spacing:.18em;color:var(--muted)}
.natal-pillar .ganzhi{font-family:var(--serif);font-size:20pt;line-height:1.4;color:var(--fox-deep);margin:1.5mm 0}
.natal-pillar .cang{font-size:7.2pt;line-height:1.65;color:var(--ink2);overflow-wrap:anywhere}
.natal-pillar .shishen{font-size:8pt;color:var(--jade-deep);margin-top:1mm}
.natal-pillar .wuxing{font-size:7.2pt;letter-spacing:.08em;color:var(--muted)}
.natal-pillar .pillar-meta{margin-top:1.5mm;padding-top:1.5mm;border-top:1px dotted var(--line2);
font-size:6.8pt;line-height:1.6;color:var(--muted)}
.natal-extras{margin:-3mm 0 5mm;border:1px solid var(--line);border-top:0;background:var(--paper-deep)}
.natal-extra{display:grid;grid-template-columns:24mm 1fr;gap:2mm;padding:1.8mm 2.4mm;font-size:7.6pt;line-height:1.7}
.natal-extra+.natal-extra{border-top:1px dotted var(--line2)}
.natal-extra b{color:var(--ink)}.natal-extra span{color:var(--ink2)}
.meter-block{margin:3mm 0 5mm;padding:3mm 3.4mm;background:var(--paper-deep);border:1px solid var(--line)}
.meter-block>h3{margin:0 0 2.5mm;font-size:9.5pt;color:var(--ink)}
.meter-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:3mm}
.meter-head{display:flex;justify-content:space-between;align-items:baseline;font-size:8.4pt;margin-bottom:1.2mm}
.meter-head b{font-family:var(--serif);font-size:11pt;color:var(--ink)}
.meter-head span{font-variant-numeric:tabular-nums;color:var(--fox-deep)}
.meter-track{height:1.8mm;background:var(--line);overflow:hidden}
.meter-fill{display:block;height:100%;background:var(--jade)}
.feature-group{margin:4mm 0 5mm;break-inside:avoid}
.feature-group>h3{margin:0 0 2.2mm;padding-bottom:1.4mm;border-bottom:1px solid var(--line);
font-family:var(--serif);font-size:11pt;color:var(--ink)}
.feature-items{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2mm}
.feature-item{padding:2.6mm 3mm;background:var(--paper);border:1px solid var(--line);border-left:2pt solid var(--jade)}
.feature-item header{display:flex;align-items:center;gap:1.6mm;flex-wrap:wrap}
.feature-item strong{font-size:9pt;color:var(--ink)}
.feature-item .meta{font-size:7.2pt;color:var(--muted)}
.feature-item p{margin:1.4mm 0 0;font-size:8.3pt;line-height:1.75;color:var(--ink2)}
.feature-badge{font-size:6.8pt;padding:.3mm 1.2mm;border:1px solid currentColor}
.feature-badge.ji{color:var(--good)}.feature-badge.xiong{color:var(--bad)}
.summary-lead{padding:2.4mm 3mm;border-left:2pt solid var(--fox);background:var(--fox-soft);
font-family:var(--serif);font-size:13pt;letter-spacing:.08em;color:var(--fox-deep)}
.summary-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:2mm;margin:3mm 0 5mm}
.summary-card{padding:3mm;background:var(--paper);border:1px solid var(--line)}
.summary-card .v{font-family:var(--serif);font-size:13pt;line-height:1.5;color:var(--ink)}
.summary-card:nth-child(3) .v{color:var(--good)}.summary-card:nth-child(4) .v{color:var(--bad)}
.score-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2mm;margin:3mm 0 5mm}
.score-card{padding:2.8mm;background:var(--paper-deep);border-top:2pt solid var(--jade)}
.score-card header{display:flex;justify-content:space-between;align-items:baseline;gap:2mm}
.score-card header b{font-size:9pt}.score-card header span{font-family:var(--serif);font-size:15pt;color:var(--jade-deep)}
.score-card p{margin:1.5mm 0 0;font-size:7.3pt;line-height:1.65;color:var(--ink2)}
.chain-flow{margin:2.5mm 0 5mm;border-left:1px solid var(--fox);padding-left:3mm}
.chain-step{position:relative;display:grid;grid-template-columns:8mm 1fr;gap:2mm;padding:2.4mm 2.8mm;
margin-bottom:2mm;background:var(--paper);border:1px solid var(--line);break-inside:avoid}
.chain-step:before{content:"";position:absolute;left:-4.6mm;top:5mm;width:2.4mm;height:2.4mm;background:var(--fox)}
.chain-index{font-family:var(--serif);font-size:11pt;color:var(--fox);font-variant-numeric:tabular-nums}
.chain-text{font-size:8.8pt;line-height:1.8;color:var(--ink2)}
.notice{margin:3mm 0;padding:3mm 3.4mm;background:var(--jade-soft);border-left:2pt solid var(--jade)}
.notice h3{margin:0 0 1.2mm;font-family:var(--serif);font-size:10pt;color:var(--jade-deep)}
.notice p,.notice li{font-size:8.5pt;line-height:1.8;color:var(--ink2)}
.notice ul{margin:1mm 0 0}
.luck-block{margin:3mm 0 5mm}.luck-block h3{font-size:9.5pt;margin:0 0 2mm}
.luck-cycle{display:flex;flex-wrap:wrap;gap:1.6mm}
.luck-cycle span{padding:1.4mm 2.2mm;border:1px solid var(--line);background:var(--paper-deep);
font-family:var(--serif);font-size:9pt;color:var(--fox-deep)}
.reasoning-panel{margin:3mm 0 5mm;border:1px solid var(--ink);background:var(--paper)}
.reasoning-head{display:flex;justify-content:space-between;align-items:center;padding:2.6mm 3.4mm;background:var(--ink);color:var(--paper)}
.reasoning-head b{font-family:var(--serif);font-size:11pt;letter-spacing:.08em}
.reasoning-head span{font-size:10pt;padding:.5mm 2mm;border:1px solid currentColor}
.reasoning-items{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2mm;padding:3mm}
.reasoning-item{padding:2.4mm;border:1px solid var(--line);background:var(--paper-deep)}
.reasoning-item header{display:flex;justify-content:space-between;gap:2mm;align-items:center}
.reasoning-item p{margin:1.2mm 0 0;font-size:8pt;line-height:1.75;color:var(--ink2)}
.reasoning-notes{padding:0 3mm 3mm;font-size:8pt;line-height:1.8;color:var(--ink2)}
/* 白话章引导句：比正文重一点，但不抢标题 */
.intro-lead{font-size:10.4pt;line-height:2;color:var(--ink);background:var(--fox-soft);
border-left:2.4mm solid var(--fox);border-radius:1.6mm;padding:3mm 4mm;margin:0 0 3mm}
h3{font-family:var(--serif);font-size:11pt;margin:3.6mm 0 1.4mm;color:var(--ink)}
details.trace{margin-top:9mm;border-top:1.4pt dotted var(--line2);padding-top:3.4mm}
details.trace summary{cursor:pointer;color:var(--muted);font-size:8.6pt;letter-spacing:.08em}
details.trace ol{font-size:8.6pt;color:var(--muted)}
footer{margin-top:10mm;padding-top:3.4mm;border-top:1.4pt dotted var(--line2);
color:var(--faint);font-size:7.6pt;line-height:1.95;letter-spacing:.04em}
.wm{position:absolute;right:17mm;bottom:9mm;color:var(--faint);font-size:6.6pt;letter-spacing:.3em}
/* —— 移动端排版约定（≤760px）——
   1) 结构不拆：梅花仍三卦横排、紫微/奇门仍多列，禁止改成竖排（竖排会把页面拉长数倍）；
   2) 图元随屏宽流体缩放：爻线 SVG 用 viewBox + width:100% 跟着列宽变窄，表格用
      table-layout:fixed + 百分比列宽，图与表都自然贴合屏宽，不做整体 transform/zoom；
   3) 文字保可读：只收敛盘图内部单格尺寸（爻线、标签、内边距），正文不改字号层级；
   4) 不横滑、不撑破：任何元素不得超出 body 宽度（报告不依赖 JS，保持自包含静态页）。 */
@media screen and (max-width:760px){
body{font-size:10.5pt}
.cover .top{flex-wrap:wrap;gap:3mm}
.logo-mark{width:23mm;height:23mm;flex:0 0 23mm}
.logo-word .bw{font-size:13pt;letter-spacing:.16em}
.ck{margin-top:8mm}
h1{font-size:21pt;margin-top:4mm;letter-spacing:0}
.sub{font-size:11pt}
.kpis{gap:2.4mm;margin-top:6mm}
.kpi-row{grid-template-columns:1fr 1fr}
.kpi-main{padding:3mm 3.4mm 2.8mm;box-shadow:1mm 1mm 0 var(--drop)}
.kpi-main .v{font-size:10.6pt}
.kpi .v{font-size:10pt}
h2{font-size:13pt;margin:8mm 0 3.4mm}
h2::before{width:7.2mm;height:7.2mm;flex:0 0 7.2mm;font-size:8pt}
.meta-grid,.summary-grid{grid-template-columns:1fr 1fr}
.score-grid,.feature-items,.reasoning-items{grid-template-columns:1fr}
.meter-grid{grid-template-columns:repeat(3,minmax(0,1fr))}
.natal-pillar{padding:2mm 1mm}.natal-pillar .ganzhi{font-size:16pt}
.natal-pillar .cang{font-size:6.4pt}
table{font-size:8.6pt}
th{width:32%}
th,td{padding:2mm 2.4mm;word-break:break-word}
.card{padding:3mm 3.4mm 3mm 11mm;font-size:9.2pt}
blockquote.quote{padding:3.4mm 4mm;font-size:9.8pt}
.wm{right:16px;bottom:12px}
/* 梅花三卦：保持横排，爻线随列宽流体收窄（不加 transform/zoom，页面不被拉长） */
body .pan-diagram .mh,
body .pan-diagram .pb{padding:4mm 3.4mm 3.6mm}
body .pan-diagram .mh-flow{flex-direction:row}
body .pan-diagram .mh-col{padding:0 1.2mm}
body .pan-diagram .mh-col + .mh-col{border-left:1px dashed #EAECEF;border-top:0;
margin-top:0;padding-top:0}
body .pan-diagram .mh-body{flex-direction:column;gap:1.6mm;align-items:stretch}
body .pan-diagram .mh-lines{flex:0 0 auto;min-width:0}
body .pan-diagram .mh-side{flex:0 0 auto;width:auto;flex-direction:row;justify-content:center;
gap:2mm;padding:0}
body .pan-diagram .mh-side > div{flex:0 0 auto}
body .pan-diagram .mh-yao{gap:.8mm}
body .pan-diagram .mh-yao svg{display:block;flex:1 1 auto;min-width:0;width:100%;max-width:126px;height:auto}
body .pan-diagram .mh-yao .no{width:2.4mm;flex:0 0 2.4mm;font-size:5.8pt}
body .pan-diagram .mh-yao .mk{width:2.8mm;flex:0 0 2.8mm;font-size:6.4pt}
body .pan-diagram .mh-sep{margin-left:2.4mm}
body .pan-diagram .mh-tag{font-size:5.8pt;padding:.4mm .7mm;border-left-width:1.2pt}
body .pan-diagram .mh-tag small{font-size:5.2pt;margin-left:.5mm}
body .pan-diagram .mh-cap{gap:1mm;white-space:nowrap;margin-bottom:2.4mm}
body .pan-diagram .mh-cap strong{font-size:9pt}
body .pan-diagram .mh-cap i{font-size:6pt}
body .pan-diagram .mh-h b{font-size:8.4pt}
body .pan-diagram .mh-top span{font-size:7.4pt}
body .pan-diagram .mh-foot{gap:1.6mm 2.6mm;margin-top:3.4mm;padding-top:2.6mm}
body .pan-diagram .mh-pill{font-size:7pt;padding:.8mm 1.8mm}
body .pan-diagram .mh-note{font-size:6.8pt}
/* 盘内表格：固定表宽 + 百分比列宽，爻线 SVG 随单元格缩放 */
body .pan-diagram table{table-layout:fixed}
body .pan-diagram table tr>*:first-child{width:16%}
body .pan-diagram table tr>*:nth-child(2){width:35%}
body .pan-diagram table tr>*:nth-child(3){width:35%}
body .pan-diagram table tr>*:last-child{width:14%}
body .pan-diagram td svg{display:block;width:100%;max-width:112px;height:auto;margin:0 auto}
body .pan-diagram th,body .pan-diagram td{padding:3px 4px;font-size:7.8pt;word-break:break-word}
body .pan-diagram .card{padding:10px 8px}
body .pan-diagram .palace{min-width:0}
/* 时间窗矩阵：窄屏改两行式清单（表格隐藏），只收字号不横滑 */
body table.matrix{display:none}
body .matrix-m{display:block}
body .matrix-m .mrow{padding:2.6mm 0}
body .win{padding:3mm 3.2mm;font-size:9.2pt;box-shadow:1mm 1mm 0 var(--drop)}
body .win-h b{font-size:11pt}
body .win-h .ev{margin-left:0;flex:1 0 100%;font-size:7.6pt}
body .win-l{padding-left:4mm}
/* 宽表窄屏：表格折成「标签＋内容」清单，永不横滑 */
body table.source-table.grid thead{display:none}
body table.source-table.grid tbody tr{display:block;padding:1.4mm 0;
border-bottom:1pt dotted var(--line2)}
body table.source-table.grid tbody tr:nth-child(even){background:transparent}
body table.source-table.grid tbody td{display:grid;grid-template-columns:24mm 1fr;gap:2mm;
border:0;padding:.7mm 2.4mm;font-size:8.4pt}
body table.source-table.grid tbody td::before{content:attr(data-label);color:var(--fox-deep);
font-weight:700;font-size:7.4pt;letter-spacing:.04em;line-height:1.7}
/* 盘面：宫格与字符画随屏宽收，不裁切 */
body .palace-grid{padding:2mm;gap:1mm}
body .palace{padding:2mm 1.8mm 1.8mm}
body .palace .p-gate{font-size:11pt}
body .palace .p-star{font-size:8pt}
body .palace-detail{margin:1.6mm 0 3mm}
body .pd-row{grid-template-columns:12mm minmax(0,1fr);gap:2mm;padding:1.8mm 2.4mm}
body .pd-line{font-size:8pt}
body .source-p.point{padding-left:0;padding-top:5mm}
body .source-p.point .p-label{position:static;display:inline-block;width:auto;
padding:.4mm 2mm;margin-bottom:1.2mm}
body .pan-essence{padding:2.8mm}
body .pe-title{flex-wrap:wrap;gap:.6mm 2mm}
body .pe-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:1.2mm}
body .pe-item{padding:1.8mm}
body .pe-item b{font-size:7.6pt}
body .verdict-card{margin:2.4mm 0 3.6mm}
body .vc-head,body .vc-body{padding-left:2.6mm;padding-right:2.6mm}
body .vc-conclusion{font-size:9.8pt}
body figure.pan-card .pan-art{font-size:6.4pt;padding:2.4mm 2.6mm}
body figure.pan-card .pan-foot{padding:2mm 2.6mm}
body .ch-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important}
body .ch-cell{grid-column:span 1!important;padding:2.2mm 2.4mm}
body .ch-hero{font-size:12pt}
body .ch-row{grid-template-columns:16mm minmax(0,1fr);padding:1.5mm 2.6mm}
body .yao-row{display:flex;flex-wrap:wrap;gap:1.2mm 2mm;padding:1.4mm 1.8mm}
body .yao-lq{flex:1 1 auto}
body .yao-mks{justify-content:flex-start}
body .wh-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:1.4mm}
body .wh-cell b{font-size:10.5pt}
body .rg-grid{gap:1mm}
body .rg-cell{min-height:12mm}
body .hr-strip{grid-template-columns:repeat(6,minmax(0,1fr))}
body .imp-row{grid-template-columns:1fr;gap:1.6mm;padding:2.2mm 2.4mm}
body .imp-b{flex-wrap:wrap}
body .fc-grid{grid-template-columns:1fr}
body .cl-item{padding:2.2mm 2.4mm}
}
@media screen and (max-width:360px){
.kpi-row{grid-template-columns:1fr}
.kpi-main .v,.kpi .v{font-size:11pt}
h1{font-size:19pt}
}
/* ===== 结构化盘图：卡阵 / 属性面板 / 爻盘 / 六宫 / 十六宫 / 时辰条 / 象目 ===== */
.ch-grid{display:grid;gap:2mm}
.ch-cell{background:var(--card);border:1pt solid var(--line2);border-radius:2.4mm;
padding:2.8mm 3mm 2.6mm;box-shadow:1mm 1mm 0 var(--drop);min-width:0}
.ch-cell.center{background:linear-gradient(180deg,#fff 0%,var(--fox-soft) 100%);
border-color:var(--fox);box-shadow:1.2mm 1.2mm 0 rgba(232,131,58,.2)}
.ch-name{font-size:7pt;letter-spacing:.1em;color:var(--muted);font-weight:700;line-height:1.5}
.ch-hero{font-family:var(--serif);font-size:14pt;font-weight:700;line-height:1.35;
margin:.6mm 0 1.2mm;letter-spacing:.08em;color:var(--ink)}
.ch-line{display:flex;align-items:baseline;gap:1.6mm;font-size:8.4pt;line-height:1.72;
color:var(--ink2);border-top:1pt dotted rgba(211,201,182,.55);padding-top:.7mm;margin-top:.7mm}
.ch-line:first-of-type{border-top:0;padding-top:0;margin-top:0}
.ch-line i{font-style:normal;font-size:6.8pt;color:var(--faint);letter-spacing:.04em;flex:0 0 auto}
.ch-line b{font-weight:600;color:var(--ink);overflow-wrap:anywhere}
.ch-panel{display:grid;gap:2.4mm}
.ch-group{border:1pt solid var(--line);border-radius:2.4mm;overflow:hidden;background:var(--card)}
.ch-group-h{background:var(--fox-soft);color:var(--fox-deep);font-weight:700;font-size:8pt;
letter-spacing:.08em;padding:1.8mm 3.2mm;border-bottom:1pt solid var(--line)}
.ch-row{display:grid;grid-template-columns:20mm minmax(0,1fr);gap:2.4mm;
padding:1.8mm 3.2mm;border-top:1pt dotted var(--line);font-size:9pt}
.ch-row:first-of-type{border-top:0}
.ch-row .k{font-size:7.6pt;color:var(--fox-deep);font-weight:700;letter-spacing:.06em;padding-top:.7mm}
.ch-row .v{color:var(--ink);line-height:1.8;overflow-wrap:anywhere;letter-spacing:.01em}
.ch-row.wide{grid-template-columns:1fr}
.yao-chart{display:grid;gap:.6mm;padding:1mm 0 0}
.yao-row{display:grid;grid-template-columns:11mm 26mm minmax(0,1fr) 14mm auto;
align-items:center;gap:2mm;padding:1.5mm 2mm;border-radius:2mm}
.yao-row:nth-child(odd){background:rgba(232,131,58,.05)}
.yao-pos{font-family:var(--serif);font-size:8.4pt;font-weight:700;color:var(--fox-deep);letter-spacing:.06em}
.yao-glyph{display:flex;gap:2.4mm;align-items:center}
.yao-glyph i{display:block;height:2.2mm;flex:1 1 0;border-radius:.5mm;
background:linear-gradient(90deg,#1F2A37,#41505f)}
.yao-glyph.broken i{flex:0 0 40%}
.yao-glyph.broken{justify-content:center}
.yao-lq{font-size:9.6pt;font-weight:700;letter-spacing:.04em;color:var(--ink)}
.yao-shen{font-size:8pt;color:var(--muted);letter-spacing:.06em}
.yao-mks{display:flex;gap:1mm;flex-wrap:wrap;justify-content:flex-end}
.yao-mk{font-size:7pt;font-weight:700;padding:.5mm 1.6mm;border-radius:20mm;
background:var(--fox-soft);color:var(--fox-deep);border:1pt solid rgba(232,131,58,.4)}
.yao-mk.xiong{background:#FBEAE7;color:var(--cinnabar);border-color:rgba(192,57,43,.35)}
.yao-mk.ji{background:var(--jade-soft);color:var(--jade-deep);border-color:rgba(47,127,107,.35)}
.wh-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:2mm}
.wh-cell{border:1pt solid var(--line2);border-radius:2.4mm;padding:2.6mm 2mm;text-align:center;
background:var(--card)}
.wh-cell b{display:block;font-family:var(--serif);font-size:12pt;letter-spacing:.1em}
.wh-cell span{display:block;font-size:7.4pt;color:var(--muted);margin-top:.6mm}
.wh-cell.hot{border-color:var(--fox);background:linear-gradient(180deg,#fff,var(--fox-soft));
box-shadow:1.2mm 1.2mm 0 rgba(232,131,58,.18)}
.wh-role{display:inline-block;margin:.9mm .5mm 0;font-size:6.6pt;font-weight:700;color:#fff;
background:var(--fox);padding:.4mm 1.4mm;border-radius:20mm}
.wh-route{display:flex;gap:1.6mm;margin-top:2.6mm;flex-wrap:wrap}
.wh-step{display:flex;align-items:center;gap:1.4mm;border:1pt dashed var(--line2);
border-radius:20mm;padding:1mm 2.6mm;background:var(--card)}
.wh-step i{font-style:normal;font-size:7pt;color:var(--muted)}
.wh-step span{font-size:9pt;font-weight:700;color:var(--fox-deep)}
.rg-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:1.6mm}
.rg-cell{border:1pt solid var(--line2);border-radius:2mm;min-height:14mm;display:flex;
flex-direction:column;align-items:center;justify-content:center;gap:.5mm;
background:var(--card);padding:1.4mm}
.rg-cell b{font-family:var(--serif);font-size:10pt;letter-spacing:.06em}
.rg-cell.hot{border-color:var(--fox);background:var(--fox-soft);box-shadow:1mm 1mm 0 var(--drop)}
.rg-mk{font-size:6.4pt;color:var(--fox-deep);font-weight:700;line-height:1.4}
.hr-strip{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:1.2mm}
.hr-cell{border:1pt solid var(--line);border-radius:1.8mm;text-align:center;
padding:1.6mm .4mm;background:var(--card)}
.hr-cell b{display:block;font-family:var(--serif);font-size:9pt}
.hr-cell span{display:block;font-size:8pt;margin-top:.4mm}
.hr-cell.xiong{border-color:rgba(192,57,43,.4);background:#FBEAE7}
.hr-cell.ji{border-color:rgba(47,127,107,.4);background:var(--jade-soft)}
.hr-cell.flat{background:var(--paper-deep)}
.imp-list{display:grid;gap:1.8mm;margin:2mm 0 4mm}
.imp-row{display:grid;grid-template-columns:56mm minmax(0,1fr);gap:3mm;
padding:2.4mm 3mm;border:1pt solid var(--line);border-radius:2.4mm;background:var(--card);
box-shadow:1mm 1mm 0 var(--drop)}
.imp-h{display:flex;flex-direction:column;gap:.6mm;min-width:0}
.imp-h b{font-family:var(--serif);font-size:9.6pt;color:var(--ink);line-height:1.5}
.imp-h span{font-size:8pt;color:var(--muted);line-height:1.65;overflow-wrap:anywhere}
.imp-b{display:flex;gap:2.4mm;align-items:flex-start;min-width:0}
.imp-tag{flex:0 0 auto;font-size:7pt;font-weight:700;padding:.6mm 2mm;border-radius:20mm;
background:var(--fox-soft);color:var(--fox-deep);letter-spacing:.06em;white-space:nowrap}
.imp-tag.jade{background:var(--jade-soft);color:var(--jade-deep)}
.imp-tag.mute{background:var(--paper-deep);color:var(--muted)}
.imp-tag.blue{background:#EAF1FB;color:#2F5F9E}
.imp-b p{margin:0;font-size:8.6pt;line-height:1.78;color:var(--ink2);overflow-wrap:anywhere}
.fc-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(56mm,1fr));gap:2.2mm;
margin:2mm 0 4mm}
.fc{border:1pt solid var(--line);border-radius:2.4mm;background:var(--card);
padding:2.6mm 3mm;box-shadow:1mm 1mm 0 var(--drop)}
.fc header{border-bottom:1pt dotted var(--line2);padding-bottom:1.6mm;margin-bottom:1.6mm}
.fc header b{font-family:var(--serif);font-size:9.6pt;line-height:1.6}
.fc-f{display:flex;gap:2mm;font-size:8.4pt;line-height:1.75;margin-top:.8mm}
.fc-f i{font-style:normal;flex:0 0 14mm;color:var(--faint);font-size:7pt;padding-top:.6mm}
.fc-f span{color:var(--ink2);overflow-wrap:anywhere}
.vd-grid{width:100%;border-collapse:collapse;font-size:8.6pt;margin:2mm 0 4mm}
.vd-grid caption{text-align:left}
.vd-grid thead th{font-size:7.6pt;color:var(--faint);font-weight:600;text-align:left;
padding:1.6mm 2.4mm;border-bottom:1pt solid var(--line);white-space:nowrap}
.vd-grid td{padding:2mm 2.4mm;border-bottom:.6pt solid var(--line2);
vertical-align:top;line-height:1.75;color:var(--ink2)}
.vd-grid tbody tr:last-child td{border-bottom:0}
.vd-name{font-weight:700;color:var(--ink);font-family:var(--serif);line-height:1.6}
.vd-cell{white-space:nowrap}
.vd-badge{display:inline-block;padding:.5mm 2mm;border-radius:2mm;font-size:8pt;
font-weight:700;line-height:1.5}
.vd-badge.ok{background:#EAF4EC;color:#2F7A45;border:.6pt solid #B7DAC2}
.vd-badge.warn{background:#FBF3E2;color:#9A6A12;border:.6pt solid #E8D3A6}
.vd-badge.mute{background:#F2F0EC;color:#8A857C;border:.6pt solid #DDD8CE}
.cl-list{display:grid;gap:2mm;margin:2mm 0 4mm}
.cl-item{display:flex;gap:3mm;padding:2.6mm 3mm;border:1pt solid var(--line);
border-radius:2.4mm;background:var(--card);box-shadow:1mm 1mm 0 var(--drop)}
.cl-no{font-family:var(--serif);font-size:11pt;color:var(--fox);flex:0 0 6mm;line-height:1.5}
.cl-body b{font-family:var(--serif);font-size:9.6pt;display:block;line-height:1.7}
.cl-body p{margin:1mm 0 0;font-size:8.6pt;color:var(--ink2);line-height:1.8}
.p-x.tone{font-weight:700;letter-spacing:.04em}
.p-x.tone.xiong{color:var(--cinnabar)}
.p-x.tone.ji{color:var(--jade-deep)}
.p-x.tone.blue{color:#2F5F9E}
/* ===== 各术盘眼 / 结论先行的专题卡 ===== */
.pan-essence{margin:0 0 4mm;padding:3.2mm 3.6mm;border:1pt solid var(--line2);
border-radius:3mm;background:linear-gradient(135deg,var(--paper-deep),#fff);
box-shadow:1.2mm 1.2mm 0 var(--drop)}
.pe-title{display:flex;align-items:baseline;gap:3mm;margin-bottom:2.2mm;
font-family:var(--serif);font-size:11.2pt;font-weight:700;color:var(--fox-deep);letter-spacing:.12em}
.pe-title small{font-family:var(--sans);font-size:7.2pt;font-weight:500;color:var(--muted);letter-spacing:.03em}
.pe-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(31mm,1fr));gap:1.8mm}
.pe-item{min-width:0;padding:2mm 2.2mm;border-top:1.6pt solid var(--fox);background:rgba(255,255,255,.84)}
.pe-item span{display:block;margin-bottom:.8mm;font-size:6.8pt;font-weight:700;
color:var(--muted);letter-spacing:.09em}
.pe-item b{display:block;font-size:8.2pt;line-height:1.65;color:var(--ink);overflow-wrap:anywhere}
.verdict-card{margin:2.6mm 0 4.4mm;border:1pt solid var(--line2);border-left:2.6pt solid var(--fox);
border-radius:2.8mm;background:var(--card);box-shadow:1.2mm 1.2mm 0 var(--drop);overflow:hidden}
.vc-head{padding:2.8mm 3.4mm;background:linear-gradient(90deg,var(--fox-soft),#fff)}
.vc-head>span{display:inline-block;margin-bottom:1mm;font-size:6.8pt;font-weight:700;
color:var(--fox-deep);letter-spacing:.14em}
.vc-conclusion{font-family:var(--serif);font-size:10.4pt;font-weight:700;line-height:1.9;color:var(--ink)}
.vc-body{padding:2.8mm 3.4mm 1mm}
.vc-body .source-p:last-child{margin-bottom:1.6mm}
.vc-body .source-p.point{margin-bottom:2.6mm}
/* ===== 结尾结论卡 / 次要字段折叠 / 网格表观感升级 ===== */
.final-verdict{border:1.4pt solid var(--fox);border-radius:3mm;
background:linear-gradient(180deg,#fff 0%,var(--fox-soft) 100%);
padding:4mm 4.6mm;box-shadow:1.6mm 1.6mm 0 var(--drop);margin:2mm 0 5mm}
.final-verdict .fv-main{font-family:var(--serif);font-size:11.6pt;font-weight:700;
line-height:1.95;margin:0;color:var(--ink)}
.final-verdict .fv-points{list-style:none;counter-reset:fv;margin:3mm 0 0;padding:0;
display:grid;gap:1.8mm}
.final-verdict .fv-points li{counter-increment:fv;display:grid;grid-template-columns:23mm 1fr;
gap:2.4mm;margin:0;padding:2mm 2.4mm;background:rgba(255,255,255,.72);border-radius:1.6mm}
.final-verdict .fv-points li::before{content:counter(fv,decimal-leading-zero);grid-column:1;
grid-row:1;font-family:var(--num);font-size:7pt;color:var(--fox-deep);letter-spacing:.08em}
.final-verdict .fv-points li span{grid-column:1;grid-row:1;padding-left:8mm;font-size:7.6pt;
font-weight:700;color:var(--fox-deep);line-height:1.75}
.final-verdict .fv-points li p{grid-column:2;grid-row:1;margin:0;font-size:8.8pt;
line-height:1.85;color:var(--ink2)}
.final-verdict .fv-sub{margin:2.4mm 0 0;padding-top:2mm;border-top:1pt dotted var(--line2);
font-size:9pt;line-height:1.85;color:var(--ink2)}
.final-verdict .fv-sub i{font-style:normal;display:inline-block;min-width:11mm;
margin-right:2mm;font-size:7.4pt;font-weight:700;color:var(--fox-deep);letter-spacing:.1em}
.imp-more{margin:0 0 4mm;border:1pt dashed var(--line2);border-radius:2.4mm;
background:var(--paper-deep);padding:2mm 3mm}
.imp-more summary{cursor:pointer;font-size:8.6pt;color:var(--fox-deep);font-weight:700;
letter-spacing:.03em;outline:none}
.imp-more .imp-list{margin-top:2.4mm}
.imp-more .imp-row{box-shadow:none;background:var(--card)}
.table-wrap>table.source-table.grid{border:1pt solid var(--line2);border-radius:2.4mm;
overflow:hidden;box-shadow:1mm 1mm 0 var(--drop);background:var(--card)}
table.source-table.grid thead th{background:linear-gradient(180deg,var(--fox-soft),#FBF1E6);
color:var(--fox-deep);border-bottom:1.2pt solid var(--fox);font-weight:700}
table.source-table.grid tbody tr:hover{background:rgba(232,131,58,.07)}
table.source-table.grid td{border-bottom:1pt dotted var(--line)}
table.source-table.grid tbody tr:last-child td{border-bottom:0}
/* ===== 封面一句话结论：把「结论」从 KPI 小卡里拎出来，单独一块大字直读 ===== */
.cover-verdict{margin-top:7mm;padding:4.2mm 4.8mm 4mm;
background:linear-gradient(180deg,#fff 0%,var(--fox-soft) 100%);
border:1pt solid var(--ink);border-left:3.2mm solid var(--cinnabar);border-radius:2.6mm;
box-shadow:1.8mm 1.8mm 0 var(--drop)}
.cover-verdict .cv-l{font-size:7pt;letter-spacing:.22em;color:var(--cinnabar);font-weight:700}
.cover-verdict .cv-v{margin:1.8mm 0 0;font-family:var(--serif);font-size:14.4pt;font-weight:700;
line-height:1.86;color:var(--ink);letter-spacing:.01em;text-wrap:pretty}
.kpis{margin-top:4.6mm}
/* 导语标签补充：套到本卦 / 什么时候算我错 / 证据 / 原文 */
.source-p.point[data-k*="套到"] .p-label{color:#2F5F9E;background:#EAF1FB}
.source-p.point[data-k*="什么时候算我错"] .p-label{color:var(--cinnabar);background:#FDF1EE}
.source-p.point[data-k*="证据"] .p-label,
.source-p.point[data-k*="原文"] .p-label{color:var(--ink2);background:var(--paper-deep)}
/* 只剩标签的段落（逐句白话 / ① 各判什么）→ 小节题头，而不是表格题注 */
p.grp-label{display:flex;align-items:center;gap:2.4mm;margin:4.6mm 0 2mm;
font-family:var(--serif);font-size:9.8pt;font-weight:700;color:var(--ink);letter-spacing:.04em}
p.grp-label::before{content:"";width:1.8mm;height:1.8mm;border-radius:50%;
background:var(--fox);flex:0 0 auto}
p.grp-label::after{content:"";flex:1 1 auto;border-top:1pt dotted var(--line2)}
/* ===== 逐句白话：原文一句、白话一句，上下成对 ===== */
.gloss{margin:1.6mm 0 4.2mm;padding-left:3.4mm;border-left:1.4pt solid var(--line2)}
.gl-row{padding:2.2mm 0;border-bottom:1pt dotted var(--line)}
.gl-row:last-child{border-bottom:0}
.gl-q{margin:0 0 1.2mm;padding:1.2mm 2.4mm;border-radius:1.2mm;background:var(--fox-soft);
font-family:var(--serif);font-size:9.2pt;line-height:1.8;color:var(--ink)}
.gl-a{margin:0;font-size:9.3pt;line-height:1.92;color:var(--ink2)}
/* ===== 标签清单：风险边界 / 分歧 / 病药 ===== */
.def-list{margin:2mm 0 4.4mm;border-top:1.4pt solid var(--ink)}
.def-row{display:grid;grid-template-columns:auto minmax(0,1fr);gap:3mm;padding:2.2mm 0;
border-bottom:1pt dotted var(--line2)}
.def-k{font-size:7.8pt;font-weight:700;color:var(--fox-deep);letter-spacing:.04em;
line-height:1.95;white-space:nowrap;padding-right:1mm}
.def-k.dot{color:var(--faint);text-align:center}
.def-v{font-size:9.3pt;line-height:1.92;color:var(--ink2)}
.def-list.bound{border-top-color:var(--cinnabar)}
.def-list.bound .def-k{color:var(--cinnabar)}
.plain-list{margin:2mm 0 3.6mm}
.plain-list p{position:relative;margin:0;padding:2.2mm 0 2.2mm 5.4mm;
border-bottom:1pt dotted var(--line2);font-size:9.2pt;line-height:1.9;color:var(--ink2)}
.plain-list p::before{content:"";position:absolute;left:0;top:3.5mm;width:1.6mm;height:1.6mm;
border-radius:50%;background:var(--fox)}
.plain-list.warn p::before{background:var(--cinnabar)}
.plain-list p:last-child{border-bottom:0}
/* ===== 说人话：白话总结单独成块 ===== */
.plain-talk{margin:2.8mm 0 3.4mm;padding:3.2mm 3.8mm;border:1pt dashed var(--line2);
border-radius:2.2mm;background:var(--paper-deep)}
.plain-talk::before{content:"说人话";display:block;margin-bottom:1.4mm;
font-size:7pt;font-weight:700;letter-spacing:.2em;color:var(--fox-deep)}
.plain-talk p{margin:0;font-size:9.8pt;line-height:1.98;color:var(--ink)}
/* ===== 设问段：为什么不是「中平」 ===== */
.why{margin:2.4mm 0;padding-left:3.6mm;border-left:1.4pt solid var(--line2)}
.why b{display:block;margin-bottom:.8mm;font-family:var(--serif);font-size:9.4pt;color:var(--ink)}
.why p{margin:0;font-size:9pt;line-height:1.9;color:var(--ink2)}
/* ===== 确定性标注：三类信号各成一色块 ===== */
.cert{margin:2.2mm 0;padding:2.8mm 3.4mm;border:1pt solid var(--line2);border-radius:2.2mm;
border-left:2.6mm solid var(--line2);background:var(--card)}
.cert b{display:block;margin-bottom:1mm;font-family:var(--serif);font-size:9.8pt}
.cert>p b{display:inline;margin:0;font-family:inherit;font-size:inherit;font-weight:700}
.cert p{margin:0;font-size:9pt;line-height:1.9;color:var(--ink2)}
.cert.ok{border-left-color:var(--jade-deep);background:var(--jade-soft)}
.cert.ok b{color:var(--jade-deep)}
.cert.warn{border-left-color:var(--fox);background:var(--fox-soft)}
.cert.warn b{color:var(--fox-deep)}
.cert.bad{border-left-color:var(--cinnabar);background:#FDF1EE}
.cert.bad b{color:var(--cinnabar)}
/* ===== 七级评级：七档刻度，当前档压深色 ===== */
.grade{margin:3mm 0 3.6mm;padding:3mm 3.6mm;background:var(--paper-deep);
border:1pt solid var(--line2);border-radius:2.4mm}
.grade-h{display:flex;align-items:baseline;gap:3mm}
.grade-h span{font-size:7.2pt;letter-spacing:.16em;color:var(--muted);font-weight:700}
.grade-h b{font-family:var(--serif);font-size:15pt;letter-spacing:.06em;color:var(--cinnabar)}
.grade-h em{margin-left:auto;font-style:normal;font-family:var(--num);font-size:11pt;color:var(--ink2)}
.grade-h em i{font-style:normal;font-size:7.4pt;color:var(--faint)}
.grade-bar{display:grid;grid-template-columns:repeat(7,1fr);gap:1mm;margin-top:2.4mm}
.grade-bar span{text-align:center;padding:1.1mm 0;border-radius:1mm;background:rgba(255,255,255,.72);
font-size:7pt;color:var(--faint)}
.grade-bar span.on{background:var(--ink);color:var(--paper);font-weight:700}
/* ===== 一行一条的记录清单：多列长表的替代版式 ===== */
.rec-list{margin:1.8mm 0 4.4mm;border-top:1.4pt solid var(--ink)}
.rec{padding:2.4mm 0;border-bottom:1pt solid var(--line)}
.rec header{display:flex;align-items:baseline;gap:2.4mm;margin-bottom:1mm}
.rec header b{font-family:var(--serif);font-size:10pt;line-height:1.6;color:var(--ink)}
.rec-badge{flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;
min-width:5.4mm;height:5.4mm;border-radius:50%;background:var(--fox);color:#fff;
font-family:var(--num);font-size:7.4pt}
.rec-f{display:grid;grid-template-columns:17mm minmax(0,1fr);gap:2.4mm;
font-size:8.8pt;line-height:1.8;color:var(--ink2)}
.rec-f i{font-style:normal;font-size:7pt;color:var(--faint);letter-spacing:.04em;line-height:2.2}
.rec.hot header b{color:var(--fox-deep)}
.rec-tag{margin-left:auto;padding:.6mm 2mm;border-radius:1mm;
font-size:7.6pt;font-weight:700;white-space:nowrap}
.rec-tag.good{color:var(--jade-deep);background:var(--jade-soft)}
.rec-tag.bad{color:var(--muted);background:var(--paper-deep)}
.rec.mute{opacity:.72}
.rec-list.tl .rec{display:grid;grid-template-columns:23mm minmax(0,1fr);gap:3mm;align-items:start}
.rec-list.tl .rec header{flex-direction:column;gap:.4mm;margin:0}
.rec-list.tl .rec header b{font-family:var(--num);font-size:11pt;color:var(--fox-deep)}
.rec-list.tl .rec-f:first-child{grid-template-columns:1fr}
.rec-list.tl .rec-f:first-child i{display:none}
.rec-list.tl .rec-f:first-child span{font-weight:700;color:var(--ink)}
/* ===== 判断矩阵 / 维度分值条 ===== */
.mx-list{margin:1.6mm 0 4.4mm;border-top:1.4pt solid var(--ink)}
.mx-row{display:grid;grid-template-columns:32mm minmax(0,1fr) 26mm;gap:3mm;
align-items:baseline;padding:2.2mm 0;border-bottom:1pt dotted var(--line2)}
.mx-item{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink)}
.mx-fact{font-size:8.8pt;line-height:1.8;color:var(--ink2)}
.mx-val{justify-self:end;text-align:right;font-size:8.4pt;font-weight:700}
.mx-val.bad{color:var(--cinnabar)}
.mx-val.good{color:var(--jade-deep)}
.mx-val.flat{color:var(--muted)}
.mx-row.key{background:rgba(232,131,58,.06);border-bottom:1pt solid var(--line2)}
.mx-row.key .mx-item{color:var(--fox-deep)}
.sb-list{margin:2mm 0 4mm}
.sb-row{padding:2.2mm 0;border-bottom:1pt dotted var(--line2)}
.sb-row .sb-top{display:flex;justify-content:space-between;align-items:baseline;gap:3mm}
.sb-name{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink)}
.sb-num{font-family:var(--num);font-size:9pt;color:var(--ink2)}
.sb-track{height:1.6mm;margin-top:1.4mm;border-radius:1mm;background:var(--line);overflow:hidden}
.sb-fill{display:block;height:100%}
.sb-fill.good{background:var(--jade-deep)}
.sb-fill.mid{background:var(--fox)}
.sb-fill.bad{background:var(--cinnabar)}
.sb-row p{margin:1.4mm 0 0;font-size:8.4pt;line-height:1.8;color:var(--ink2)}
.sb-row.total{display:flex;flex-wrap:wrap;align-items:baseline;gap:1mm 4mm;
padding-top:2.6mm;border-top:1.4pt solid var(--ink);border-bottom:0}
.sb-row.total .sb-num{font-family:var(--serif);font-size:13pt;color:var(--cinnabar)}
.sb-row.total p{flex:1 0 100%;margin:0}
/* ===== 盘面影响总表：行式清单（不再一项一卡） ===== */
.imp-list{margin:1.6mm 0 4mm;border-top:1.4pt solid var(--ink)}
.imp-row{display:grid;grid-template-columns:44mm minmax(0,1fr);gap:3mm;
align-items:baseline;padding:2mm 0;border:0;border-bottom:1pt dotted var(--line2);
border-radius:0;background:transparent;box-shadow:none}
.imp-h{display:block}
.imp-h b{font-family:var(--serif);font-size:9.4pt;line-height:1.6;color:var(--ink)}
.imp-h span{display:block;margin-top:.4mm;font-size:7.6pt;line-height:1.6;color:var(--muted)}
.imp-b{display:flex;flex-wrap:wrap;align-items:baseline;gap:1.6mm}
.imp-b span{font-size:8.6pt;line-height:1.8;color:var(--ink2)}
.imp-b p{margin:0}
.imp-more{border:0;border-top:1.2pt dotted var(--line2);border-radius:0;background:transparent;padding:2mm 0}
.imp-more summary{color:var(--muted);font-weight:600}
.imp-more .imp-list{margin-top:2mm}
.imp-more .imp-row{background:transparent;border:0;border-bottom:1pt dotted var(--line)}
/* 对照矩阵：去外框、去竖线，只留横向细线与表头小字，读起来像排过的表 */
.table-wrap>table.source-table.grid{border:0;border-top:1.4pt solid var(--ink);
border-radius:0;box-shadow:none;background:transparent}
table.source-table.grid thead th{padding:2mm 2.4mm 2mm 0;border:0;
border-bottom:1pt solid var(--line2);background:transparent;text-align:left;
font-size:7.4pt;font-weight:700;color:var(--muted);letter-spacing:.1em}
table.source-table.grid tbody td{padding:2.4mm 2.4mm 2.4mm 0;border:0;
border-bottom:1pt dotted var(--line);font-size:9pt;line-height:1.8;vertical-align:top}
table.source-table.grid tbody td:first-child{font-family:var(--serif);font-weight:700;color:var(--ink)}
table.source-table.grid tbody tr:nth-child(even){background:rgba(232,131,58,.035)}
/* 起卦信息汇总：去框的键值行 ===== */
.table-wrap>table.source-table.kv{border:0;border-top:1.4pt solid var(--ink);
border-radius:0;box-shadow:none;background:transparent}
table.source-table.kv th{width:24%;padding:2.2mm 3mm 2.2mm 0;border:0;background:transparent;
font-size:7.6pt;font-weight:700;color:var(--muted);letter-spacing:.08em}
table.source-table.kv td{padding:2.2mm 0;border:0;border-bottom:1pt dotted var(--line);
font-size:9pt;line-height:1.85}
table.source-table.kv tr+tr{border-top:0}
table.source-table.kv tr:last-child td{border-bottom:0}
/* 术语解读当卡头时：别用结论的字重压住正文 */
.vc-head[data-k*="术语"]{background:var(--paper-deep)}
.vc-head[data-k*="术语"] .vc-conclusion{font-size:9.6pt;font-weight:600;line-height:1.9}
/* 结尾总结：主句之后的白话正文 */
.final-verdict .fv-plain{margin:2mm 0 0;font-size:9.4pt;line-height:1.95;color:var(--ink2)}
.final-verdict .fv-ask{margin:0 0 3.2mm;font-size:9pt;line-height:1.85;color:var(--ink2)}
.final-verdict .fv-ask span{display:inline-block;margin-right:2.4mm;padding:.5mm 1.8mm;
border-radius:1mm;background:var(--paper-deep);font-size:7pt;font-weight:700;
color:var(--muted);letter-spacing:.1em}
.final-verdict .fv-part{margin-top:3.4mm;padding-top:2.8mm;border-top:1pt dotted var(--line2)}
.final-verdict .fv-h{margin:0 0 1.4mm;font-size:7.4pt;font-weight:700;
letter-spacing:.16em;color:var(--fox-deep)}
.final-verdict .fv-t{margin:0;font-size:9.6pt;line-height:2.02;color:var(--ink)}
.final-verdict .fv-ul{list-style:none;margin:0;padding:0}
.final-verdict .fv-ul li{position:relative;margin:0;padding:1.6mm 0 1.6mm 5mm;
border-bottom:1pt dotted var(--line2);font-size:9.4pt;line-height:1.94;color:var(--ink)}
.final-verdict .fv-ul li:last-child{border-bottom:0}
.final-verdict .fv-ul li::before{content:"";position:absolute;left:0;top:3mm;
width:1.5mm;height:1.5mm;border-radius:50%;background:var(--fox)}
.final-verdict .fv-points{margin-top:3.4mm;padding-top:2.6mm;border-top:1pt dotted var(--line2)}
.final-verdict .fv-points li{grid-template-columns:9mm minmax(0,1fr);gap:0 2.4mm}
.final-verdict .fv-points li::before{grid-row:1/3}
.final-verdict .fv-points li span{grid-column:2;grid-row:1;padding-left:0;
font-size:8pt;letter-spacing:.02em;color:var(--fox-deep)}
.final-verdict .fv-points li p{grid-column:2;grid-row:2;margin-top:.8mm;
font-size:9pt;line-height:1.86;color:var(--ink2)}
/* 今日可行的一小步：底稿正文里的一步，单独压成行动块 */
.step-line{margin:1.6mm 0 3mm;padding:3.2mm 3.6mm;border:1pt solid var(--line2);
border-left:2.6mm solid var(--fox);border-radius:2.2mm;background:var(--fox-soft);
font-size:9.6pt;line-height:1.95;color:var(--ink)}
.rec-list.tl .rec-f{grid-template-columns:24mm minmax(0,1fr)}
@media screen and (max-width:760px){
.cover-verdict{padding:3.2mm 3.6mm}
.cover-verdict .cv-v{font-size:12.4pt}
.def-row{grid-template-columns:auto minmax(0,1fr);gap:2mm}
.rec-list.tl .rec{grid-template-columns:1fr;gap:.8mm}
.mx-row{grid-template-columns:1fr;gap:.8mm}
.mx-val{justify-self:start;text-align:left}
.rec-f{grid-template-columns:14mm minmax(0,1fr)}
.imp-row{grid-template-columns:1fr;gap:1mm}
.grade-bar span{font-size:6pt}
}
/* ===== 编号小节：分歧 ①②③④ 共用一套编号版式 ===== */
.step-row{display:grid;grid-template-columns:7mm minmax(0,1fr);gap:2.4mm;
padding:2.2mm 0;border-bottom:1pt dotted var(--line2)}
.step-n{font-family:var(--num);font-size:9pt;line-height:1.9;color:var(--fox-deep)}
.step-v b{display:block;margin-bottom:.6mm;font-family:var(--serif);font-size:9.6pt;color:var(--ink)}
.step-v p{margin:0;font-size:9.2pt;line-height:1.9;color:var(--ink2)}
/* ===== 六爻盘图：一行一爻，世应行着色，爻线加粗 ===== */
.yao-chart{display:grid;gap:0;padding:1.4mm 3mm 2mm}
.yao-row{grid-template-columns:12mm 30mm minmax(0,1fr) 15mm auto;gap:2.4mm;
padding:2.2mm 2mm;border-radius:0;border-top:1pt dotted var(--line)}
.yao-row:first-child{border-top:0}
.yao-row:nth-child(odd){background:transparent}
.yao-row.shiy{background:var(--fox-soft)}
.yao-row.ying{background:var(--jade-soft)}
.yao-row.shiy .yao-pos{color:var(--cinnabar)}
.yao-row.ying .yao-pos{color:var(--jade-deep)}
.yao-glyph i{height:2.6mm;border-radius:.4mm}
.yao-lq{font-family:var(--serif);font-size:10.6pt;letter-spacing:.02em}
.yao-shen{font-size:8.2pt}
@media screen and (max-width:760px){
.yao-chart{padding:1mm 2mm 1.6mm}
.yao-row{grid-template-columns:10mm 24mm minmax(0,1fr) auto;gap:1.4mm 2mm}
.yao-shen{grid-column:4}
}
@media print{
@page{size:A4;margin:15mm 15mm 13mm}
body{background:#fff}
.page{width:auto;min-height:0;margin:0;padding:0;box-shadow:none;background-size:3mm 3mm}
.cover{page-break-after:avoid}
h2{page-break-after:avoid;break-after:avoid}
table,.card,.seg,.step,blockquote,details{page-break-inside:avoid;break-inside:avoid}
.wm{display:none}
}
"""

# 旧版小头像仅在独立分发、工作区品牌主标不可用时兜底。
_MASCOT_FALLBACK_B64 = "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"

# 品牌主标：用户确认的「灵狐主标·青玉」完整形象，内联后报告仍为自包含单文件。
def _load_mascot_b64():
    mascot_paths = [
        os.path.join(ROOT, "assets", "brand", "yaohu-tuzhi-fox-jade.jpg"),
        os.path.join(os.path.dirname(os.path.dirname(ROOT)),
                     "brand", "assets", "yaohu-tuzhi-fox-jade.jpg"),
    ]
    for mascot_path in mascot_paths:
        try:
            with open(mascot_path, "rb") as f:
                data = f.read()
        except OSError:
            continue
        if data:
            return base64.b64encode(data).decode("ascii")
    return _MASCOT_FALLBACK_B64


MASCOT_B64 = _load_mascot_b64()

_VERDICT_CLASS = {"吉": "ji", "大吉": "ji", "凶": "xiong", "中": "zhong", "中性": "zhong", "信号冲突": "xiong"}
_DIR_CLASS = {"偏涨": "ji", "震荡偏强": "ji", "震荡": "zhong",
              "震荡偏弱": "xiong", "偏跌": "xiong"}


def _e(s):
    return _html.escape(str(s or ""))


def to_html(doc):
    meta = doc["meta"]
    digest = _reading_digest(doc)
    parts = []
    brand = meta.get("品牌") or "爻狐涂知"
    brand_sub = meta.get("品牌副标") or "YAOHU TUZHI"
    conf_order = {"高": 0, "中": 1, "低": 2}
    conf = min((c.get("confidence") for c in doc["claims"] if c.get("confidence") in conf_order),
               key=lambda x: conf_order[x], default="—")
    plain = digest.get("plain") or ""
    cover_src = digest.get("cover") or meta.get("综合结论") or ""
    # 封面优先用底稿写好的「一句话定性」；只有它被评分前缀占满时，才换成白话段的首句。
    if re.search(r"^(?:中偏上|上上|上吉|中上|中平|中下|下平|下下)\s*[（(]|综合\s*\d+\s*/\s*100",
                 cover_src):
        cover_src = plain or cover_src
    concl = _kpi_text(cover_src, limit=120)
    kpis = [("术法", meta.get("方法") or "—",
             "多术互参" if "参断" in str(meta.get("方法")) else "单术立盘"),
            ("占期", meta.get("占期") or "—", "起盘时刻"),
            ("置信", conf, "整体判断强度")]
    kpi_html = ('<div class="kpi-row">'
                + "".join(f'<div class="kpi"><div class="l">{_e(l)}</div>'
                          f'<div class="v">{_e(v)}</div>'
                          f'<div class="s">{_e(s)}</div></div>' for l, v, s in kpis)
                + "</div>")
    verdict_html = (f'<div class="cover-verdict"><div class="cv-l">一句话结论</div>'
                    f'<p class="cv-v">{_e(concl)}</p></div>') if concl and concl != "—" else ""
    meta_strip = "".join(f'<span><i>{_e(k)}</i>{_e(meta[k])}</span>'
                         for k in ("方法", "占期", "生成时间") if meta.get(k))
    essence = [x for x in (meta.get("盘眼") or [])
               if isinstance(x, dict) and x.get("label") and x.get("value")]
    essence_html = ""
    if essence:
        cells = "".join(f'<div class="pe-item"><span>{_e(_public(x["label"]))}</span>'
                        f'<b>{_e(_public(x["value"]))}</b></div>' for x in essence[:5])
        essence_html = (f'<section class="pan-essence"><div class="pe-title">盘眼'
                        f'<small>先抓住本术最关键的 {len(essence[:5])} 项</small></div>'
                        f'<div class="pe-grid">{cells}</div></section>')
    ask = meta.get("问事") or ""
    parts.append(f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{_e(doc['title'])}</title><style>{_CSS}</style></head><body>
<div class="page">
<section class="cover">
  <div class="top">
    <div class="logo">
      <div class="logo-mark"><img src="data:image/jpeg;base64,{MASCOT_B64}" alt="涂青玉·完整灵狐主标"></div>
      <div class="logo-word"><div class="bw">{_e(brand)}</div><div class="bs">{_e(brand_sub)}</div></div>
      <div class="logo-seal">
        <svg viewBox="0 0 64 64" aria-hidden="true"><rect x="1" y="1" width="62" height="62" rx="9" fill="#C0392B"/><g fill="none" stroke="#FDFBF6" stroke-width="4.4" stroke-linecap="round"><line x1="21" y1="12" x2="43" y2="29"/><line x1="43" y1="12" x2="21" y2="29"/><line x1="21" y1="35" x2="43" y2="52"/><line x1="43" y1="35" x2="21" y2="52"/></g></svg>
      </div>
    </div>
    <div class="chip">占断报告</div>
  </div>
  <div class="ck">一 爻 知 几</div>
  <h1>{_e(doc['title'])}</h1>
  <div class="rule"></div>
  <div class="sub">{_e(meta.get('方法') or '')}{('　·　' + _e(meta['占期'])) if meta.get('占期') else ''}</div>
  {f'<p class="stand">问事：{_e(ask)}</p>' if ask else ''}
  {verdict_html}
  <div class="kpis">{kpi_html}</div>
</section>
{essence_html}
{f'<div class="meta-strip">{meta_strip}</div>' if meta_strip else ''}""")

    it = doc.get("intro")
    source = doc.get("source_sections") or []
    source_roles = {s.get("role") for s in source}
    source_has_step = any(re.search(r"今日可行|一小步", (s.get("title") or "") + " " + " ".join(
        b.get("text") or "" for b in (s.get("blocks") or []) if b.get("type") == "subheading"))
        for s in source)
    if it:
        parts.append("<h2>投资占卜（白话版）</h2>")
        if it["lead"]:
            parts.append(f'<p class="intro-lead">{_e(it["lead"])}</p>')
        for b in it["blocks"]:
            parts.append(f'<h3>{_e(b["h"])}</h3><p>{_e(b["p"])}</p>')
        if it["table"]:
            rows = "".join(f'<tr><th>{_e(x["术"])}</th><td>{_e(x["白话"])}'
                           f'<span class="ev">（管 {_e(x["档"])}）</span></td></tr>'
                           for x in it["table"])
            parts.append(f"<table>{rows}</table>")
        if it["howto"]:
            parts.append('<p class="ev">怎么读这份报告：</p><ol class="buy-ok">'
                         + "".join(f"<li>{_e(x)}</li>" for x in it["howto"]) + "</ol>")

    if doc["facts"] and not source:
        rows = "".join(f"<tr><th>{_e(f['name'])}</th><td>{_e(f['value'])}</td></tr>"
                       for f in doc["facts"])
        parts.append(f"<h2>盘面事实</h2><table>{rows}</table>")
    if doc.get("diagram") and not source:
        dg = doc["diagram"]
        parts.append(f'<style>{dg.get("css", "")}</style>'
                     f'<div class="pan-diagram">{dg.get("html", "")}</div>')

    if doc.get("highlights") and not source:
        lis = "".join(f"<li>{_e(x)}</li>" for x in doc["highlights"])
        parts.append(f"<h2>三句话看懂</h2><div class=\"hl\"><ol class=\"buy-ok\">{lis}</ol></div>")

    if doc.get("terms"):
        rows = "".join(
            f'<tr><th>{_e(t["词"])}</th><td>{_e(t["义"])}'
            f'<span class="ev">本盘：{_e(t["盘"] or "—")}</span></td></tr>'
            for t in doc["terms"])
        parts.append(f"<h2>术语小抄</h2><table>{rows}</table>")

    _extra = doc.get("extra_sections") or []
    _used_extra = set()
    for source_sec in source:
        _st = _source_title(source_sec)
        parts.append(_h2(_st))
        parts.append(_source_blocks_html(source_sec.get("blocks"), ctx=_st))
        if source_sec.get("role") == "facts" and doc.get("diagram"):
            dg = doc["diagram"]
            parts.append(f'<style>{dg.get("css", "")}</style>'
                         f'<div class="pan-diagram">{dg.get("html", "")}</div>')
        for _i, _ex in enumerate(_extra):
            if _i in _used_extra:
                continue
            if _ex.get("after") and _ex["after"] in _st:
                parts.append(f'<h2>{_e(_ex["title"])}</h2>'
                             f'<div class="extra-sec">{_e(_ex["body"]).replace("\n", "<br>")}</div>')
                _used_extra.add(_i)
    for _i, _ex in enumerate(_extra):
        if _i not in _used_extra:
            parts.append(f'<h2>{_e(_ex["title"])}</h2>'
                         f'<div class="extra-sec">{_e(_ex["body"]).replace("\n", "<br>")}</div>')

    mt = doc.get("matrix")
    if mt:
        parts.append("<h2>时间窗矩阵</h2>")
        if mt["note"]:
            parts.append(f'<p class="ev">{_e(mt["note"])}</p>')
        head = "".join(f"<th>{_e(c)}</th>" for c in _MATRIX_COLS)
        body = ""
        mob = ""
        for r in mt["rows"]:
            cls = _DIR_CLASS.get(r["方向"], "zhong")
            deg = '<span class="tag xiong">降级</span>' if r["降级"] else ""
            body += (f'<tr><th>{_e(r["档"])}</th>'
                     f'<td><span class="tag {cls}">{_e(r["方向"])}</span>{deg}</td>'
                     f'<td>{_e(r["评级"])}·{_e(r["强度"])}</td>'
                     f'<td>{_e(r["置信"])}</td><td>{_e(r["节点"])}</td></tr>')
            # 窄屏形态：两行式清单。5 列硬塞进 320px 会把表头竖排断字、节点数字拆行，
            # 故窄屏不显示表格，改用「档位＋方向」一行、「评级/强度/置信/节点」一行的清单。
            mob += (f'<div class="mrow"><b>{_e(r["档"])}</b>'
                    f'<span class="tag {cls}">{_e(r["方向"])}</span>{deg}'
                    f'<span class="meta">{_e(r["评级"])}·{_e(r["强度"])}　'
                    f'置信{_e(r["置信"])}　{_e(r["节点"])}</span></div>')
        parts.append(f'<table class="matrix"><thead><tr>{head}</tr></thead>'
                     f'<tbody>{body}</tbody></table>'
                     f'<div class="matrix-m">{mob}</div>')

        parts.append("<h2>逐窗解读</h2>")
        for r in mt["rows"]:
            cls = _DIR_CLASS.get(r["方向"], "zhong")
            ev = (f'<span class="ev">{_e(r["评级"])} · 强度{_e(r["强度"])} · '
                  f'置信{_e(r["置信"])} · 关键节点 {_e(r["节点"])}</span>')
            items = "".join(
                f'<li><b>{_e(x["术"])}</b>（{_e(x["方向"])}）：{_e(x["依据"])}</li>'
                for x in r["术断"])
            gua = (f'<li><b>卦象</b>：六爻 {_e(r["六爻"])}；梅花 {_e(r["梅花"])}</li>'
                   if (r["六爻"] or r["梅花"]) else "")
            dat = f'<li><b>事实对照</b>：{_e(r["数据"])}</li>' if r["数据"] else ""
            bh = f'<p class="bh">白话：{_e(r["白话"])}</p>' if r["白话"] else ""
            txt = f'<p>{_e(r["断"])}</p>' if r["断"] else ""
            parts.append(
                f'<div class="win"><div class="win-h"><b>{_e(r["档"])}</b>'
                f'<span class="tag {cls}">{_e(r["方向"])}</span>{ev}</div>'
                f'{txt}<ul class="win-l">{items}{gua}{dat}</ul>{bh}</div>')

    if doc.get("shijia"):
        parts.append("<h2>时家五术（分工与断语）</h2>")
        parts.append('<p class="ev">这四术都以「占时」立盘、不含标的与周期：同一占时必然同盘，'
                     '故各起一盘，再按取象分工对应到各自负责的档位——改时重起等于篡改起课时刻，不做。</p>')
        rows = "".join(
            f'<tr><th>{_e(s["术"])}</th>'
            f'<td><span class="ev">负责 {_e(s["覆盖"])}</span><br>{_e(s["盘"])}<br>'
            f'<span class="tag {_DIR_CLASS.get(s["方向"], "zhong")}">{_e(s["方向"])}</span> '
            f'{_e(s["断"])}</td></tr>'
            for s in doc["shijia"])
        parts.append(f"<table>{rows}</table>")

    if "quotes" not in source_roles:
        parts.append("<h2>原文依据</h2>")

    if doc["quotes"] and not source:
        for q in doc["quotes"]:
            if q["quote"]:
                parts.append(f'<blockquote class="quote">「{_e(q["quote"])}」'
                             f'<cite>——{_e(q["book"])}</cite></blockquote>')
            else:
                parts.append(f'<p class="ev">出处：{_e(q["book"])}（未附原句，按书名回查）</p>')
    elif "quotes" not in source_roles:
        parts.append('<p class="ev">本次断语依断法规则推演，未直接引用典籍原句。</p>')

    if doc["segments"] and not source:
        parts.append("<h2>分段推理</h2>")
        for s in doc["segments"]:
            cls = _VERDICT_CLASS.get(s["verdict"], "zhong")
            parts.append(f'<div class="seg"><b>{_e(s["name"])}</b>'
                         f'<span class="tag {cls}">{_e(s["verdict"])}</span><br>'
                         f'{_e(s["detail"])}</div>')

    if not source:
        parts.append("<h2>断语与依据</h2>")
    for i, c in enumerate(doc["claims"] if not source else [], 1):
        parts.append(f'<div class="card"><b>{i}.</b> {_e(c["text"])}<br>'
                     f'<span class="ev">依据：{_e(c["evidence"])}　'
                     f'置信度：{_e(c["confidence"])}</span></div>')
    if doc["conflict"] and not source:
        parts.append('<div class="warn">⚠ 两法结论相反，已降级为「信号冲突，仅供参考」。</div>')

    if "timing" not in source_roles:
        parts.append(f"<h2>应期</h2><p>{_e(doc['timing'])}"
                     f"{('（' + _e(doc['timing_note']) + '）') if doc['timing_note'] else ''}</p>")

    if doc.get("buy") or doc.get("holding"):
        parts.append("<h2>该不该买（口径拆解）</h2>")
        if doc.get("buy"):
            if doc["buy"]["能回答"]:
                lis = "".join(f"<li>{_e(x)}</li>" for x in doc["buy"]["能回答"])
                parts.append(f'<p class="ev">术数能回答的：</p><ul class="buy-ok">{lis}</ul>')
            if doc["buy"]["不能回答"]:
                parts.append(f'<div class="warn">⚠ 术数不能回答的：{_e(doc["buy"]["不能回答"])}</div>')
        if doc.get("holding"):
            parts.append(f'<div class="step"><b>适配持有期</b>：{_e(doc["holding"].get("适配", "—"))}'
                         f'<br><b>不宜</b>：{_e(doc["holding"].get("不宜", "—"))}</div>')

    if "actions" not in source_roles:
        parts.append("<h2>趋吉避凶</h2><ul>"
                     f"<li><b>趋吉</b>：{_e(doc['qu'] or '—')}</li>"
                     f"<li><b>避凶</b>：{_e(doc['bi'] or '—')}</li></ul>")

    if not source and "baihua" not in source_roles:
        parts.append("<h2>白话解读</h2><ul>"
                     f"<li><b>术语解读</b>：{_e(doc['shuyu'] or '—')}</li>"
                     f"<li><b>问事解读</b>：{_e(doc['wenshi'] or '—')}</li></ul>")

    if doc.get("limitation") and not any("边界" in (s.get("title") or "") for s in source):
        parts.append(f'<h2>边界（不得往哪推断）</h2><p class="ev">{_e(doc["limitation"])}</p>')

    if doc["step"] and not source and not source_has_step:
        parts.append(f'<h2>今日可行的一小步</h2><div class="step">{_e(doc["step"])}</div>')

    # 结尾只讲人话：你问的 → 一句话 → 盘面怎么说 → 落到你身上 → 现在就能做。
    # 不再把评分、用神、世应、应期干支这些盘面字段搬进总结——那是过程，不是结论。
    np = _plain_parts(doc) if source else {}
    narr = _narrative(np, digest, meta)
    if narr:
        blocks = []
        for h, t in narr:
            if h == "一句话":
                blocks.append(f'<p class="fv-main">{_e(t)}</p>')
            elif h == "你问的":
                blocks.append(f'<p class="fv-ask"><span>你问的事</span>{_e(t)}</p>')
            elif isinstance(t, list):
                lis = "".join(f"<li>{_e(x)}</li>" for x in t)
                blocks.append(f'<div class="fv-part"><p class="fv-h">{_e(h)}</p>'
                              f'<ul class="fv-ul">{lis}</ul></div>')
            else:
                blocks.append(f'<div class="fv-part"><p class="fv-h">{_e(h)}</p>'
                              f'<p class="fv-t">{_e(t)}</p></div>')
        parts.append('<h2>结论总结</h2><div class="final-verdict">'
                     + "".join(blocks) + "</div>")

    if not any(re.match(r"^\s*免责", s.get("title") or "") for s in source):
        parts.append("<h2>免责声明</h2>")
    parts.append(f"<footer>{_e(doc['disclaimer'])}</footer>")

    if doc.get("raw") and not source:
        parts.append('<details class="trace"><summary>附录：原始分析（校验信息）</summary>'
                     '<p class="ev">本节保留未降噪的原始字段与证据定位，供复核；'
                     '对外正文以上文为准，内容一字未删。</p><ol>')
        for c in doc["raw"].get("claims") or []:
            if not isinstance(c, dict):
                continue
            evs = "；".join(
                f'{_e(ev.get("type"))}:{_e(ev.get("ref"))}'
                + (f'（quote={_e(ev.get("quote"))}）' if ev.get("quote") else "")
                for ev in (c.get("evidence") or []) if isinstance(ev, dict))
            parts.append(f'<li>{_e(c.get("text"))}<br><span class="ev">证据：{evs}'
                         f'　置信度：{_e(c.get("confidence"))}</span></li>')
        parts.append("</ol></details>")
    parts.append('<div class="wm">传统文化研习</div>')
    parts.append("</div></body></html>")
    return "".join(parts)


def check_sections(md, html=None):
    """结构完整性：六段必须齐全（只增不减）。返回缺失列表。"""
    def missing(text):
        out = []
        for s in REQUIRED_SECTIONS:
            # 厚解读底稿把这一节写成「白话总结」，同样是白话解读，不另起一节
            keys = (s, "白话") if s == "白话解读" else (s,)
            if not any(k in text for k in keys):
                out.append(s)
        return out

    miss = missing(md)
    if html is not None:
        miss += [f"html:{s}" for s in missing(html)]
    return miss


def write(doc, out_prefix):
    """写出 md + html，返回 (md_path, html_path)。缺段直接拒绝（不产出残缺报告）。"""
    from util import workplace

    out_prefix = workplace.output_path(out_prefix, "report")
    md_text, html_text = to_md(doc), to_html(doc)
    miss = check_sections(md_text, html_text)
    if miss:
        raise ValueError("报告缺段，拒绝产出：" + "、".join(miss))
    d = os.path.dirname(os.path.abspath(out_prefix))
    if d and not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
    md_path, html_path = out_prefix + ".md", out_prefix + ".html"
    with open(md_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md_text)
    with open(html_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(html_text)
    return md_path, html_path


def _strip_appendix(text):
    """附录「原始分析」是给人复核的，允许含内部标识；泄漏检查只看正文。"""
    for m in ("## 附录：原始分析", "<details class=\"trace\"", "<h2>附录：原始分析"):
        i = (text or "").find(m)
        if i >= 0:
            return text[:i]
    return text or ""


def leakage(doc):
    """渲染后自检：正文（不含附录）里不该再有内部标识。返回命中列表。"""
    from gate import review
    hits = []
    for name, text in (("md", to_md(doc)), ("html", to_html(doc))):
        for h in review.leakage(_strip_appendix(text)):
            hits.append(f"{name}:{h['kind']}「{h['match']}」")
    return hits


def _default_out_dir():
    """默认报告目录：当前工作区 `workplace/report`。"""
    from util import workplace

    env = os.environ.get("YAOHU_OUT_DIR", "").strip()
    return workplace.output_path(env) if env else workplace.output_dir("report")


def _safe_name(s):
    return re.sub(r'[\\/:*?"<>|\s]+', "_", str(s or "报告")).strip("_") or "报告"


def main(argv):
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    import argparse
    ap = argparse.ArgumentParser(description="断卦报告渲染：Markdown + 自包含 HTML")
    ap.add_argument("--payload", required=True, help="duan-v1 结构化断语 JSON")
    ap.add_argument("--pan", default=None, help="盘面事实层 JSON（可选，用于回查证据）")
    ap.add_argument("--method", default=None, help="术法名（用于推理链）")
    ap.add_argument("--chain", action="store_true", help="按 --method 跑分段推理链并写入报告")
    ap.add_argument("--embed-pan", action="store_true", help="把盘图（SVG/九宫格）内联进 HTML")
    ap.add_argument("--no-raw", action="store_true",
                    help="不附「原始分析」附录（默认附，保证原始内容一字不丢）")
    ap.add_argument("--out", default=None,
                    help="输出前缀（生成 .md 与 .html）；默认写 工作区/workplace/report/<方法_时间>；"
                         "相对路径也落在该目录，可用 YAOHU_OUT_DIR 改目录")
    ap.add_argument("--strict", action="store_true", help="先过结构化 gate，不过则不出报告")
    a = ap.parse_args(argv)

    with open(a.payload, encoding="utf-8") as f:
        payload = json.load(f)
    pan = None
    if a.pan:
        with open(a.pan, encoding="utf-8") as f:
            pan = json.load(f)

    if a.strict:
        from gate import review
        r = review.review_structured(payload, pan_json=pan)
        if not r["pass"]:
            print("质检未通过，拒绝出报告：")
            for i in r["issues"]:
                print(f"  - [{i['id']}] {i['detail']}")
            return 1

    chain = None
    if a.chain and a.method:
        from judge import reasoning_chain
        chain = reasoning_chain.run(a.method, pan or {})

    diagram = pan_diagram(a.method, pan) if (a.embed_pan and a.method) else None
    if a.embed_pan and a.method and diagram is None:
        print(f"⚠ {a.method} 暂无盘图可嵌（仅 梅花/六爻/奇门/大六壬/太乙/紫微 有）")

    doc = build(payload, pan=pan, chain=chain, diagram=diagram,
                include_raw=not a.no_raw,
                meta={"方法": a.method} if a.method else None)
    hits = leakage(doc)
    prefix = a.out
    if not prefix:
        base = _default_out_dir()
        os.makedirs(base, exist_ok=True)
        name = _safe_name(f"{doc['meta'].get('方法', '报告')}"
                          f"_{_dt.datetime.now().strftime('%Y%m%d_%H%M')}")
        prefix = os.path.join(base, name)
    md_path, html_path = write(doc, prefix)
    print(f"已生成：\n  {md_path}\n  {html_path}")
    if hits:
        print("⚠ 渲染后仍检出内部标识（应从 payload 清掉）：")
        for h in hits[:5]:
            print("  - " + h)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
