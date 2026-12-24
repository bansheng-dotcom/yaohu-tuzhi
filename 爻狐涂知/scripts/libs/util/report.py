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
  对外交付统一走厚解读底稿产线（本模块只作为内部渲染库被 cast.py / report_adapter 调用）：
    python scripts/cast.py <术法> --report-from <底稿.md> --out <报告前缀>
  `report.py --payload <json> --out ...` 直出入口已封口，不再接受结构化 payload 直接出报告。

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

# 术法 → 主题 slug：body[data-shufa] 与逐术盘图都靠它分流
_SHUFA_SLUGS = (
    ("小六壬", "xiaoliuren"), ("大六壬", "daliuren"), ("六爻", "liuyao"),
    ("梅花", "meihua"), ("奇门", "qimen"),
    # 合婚（CLI 方法名「八字合婚」）须排在「八字」之前，否则会被误判为 bazi
    ("合婚", "hehun"), ("八字", "bazi"), ("紫微", "ziwei"),
    ("七政", "qizheng"), ("金口诀", "jinkoujue"), ("择日", "zeri"),
    ("风水", "fengshui"), ("投资", "touzi"), ("太乙", "taiyi"),
    ("射覆", "shefu"), ("失物", "shiwu"),
    ("测字", "cezi"), ("相术", "xiangshu"), ("天文", "tianwen"),
    ("多术互参", "duoshu"),
    ("其他", "qita"),
)
_CUR = {"slug": "qita", "name": ""}


def _shufa_slug(name):
    txt = str(name or "")
    for key, slug in _SHUFA_SLUGS:
        if key in txt:
            return slug
    return "qita"


def _ds():
    """报告设计系统运行时模块（tokens / 语义键 / 蓝图审计）。"""
    for path in (("util", "design_system"), ("libs.util", "design_system")):
        try:
            mod = __import__(".".join(path), fromlist=["design_system"])
            return mod
        except Exception:
            continue
    return None


def _pans():
    """逐术盘图模块：既可作 util.report_pans，也可作 libs.util.report_pans 导入。"""
    for path in (("util", "report_pans"), ("libs.util", "report_pans")):
        try:
            mod = __import__(".".join(path), fromlist=["report_pans"])
            return mod
        except Exception:
            continue
    return None


def _tables():
    """表视觉化模块：把表按表型重画成图版组件。"""
    for path in (("util", "report_tables"), ("libs.util", "report_tables")):
        try:
            mod = __import__(".".join(path), fromlist=["report_tables"])
            return mod
        except Exception:
            continue
    return None


def _atlas():
    """信息图化模块：把表类组件按语义重设计为信息图版式。"""
    for path in (("util", "report_atlas"), ("libs.util", "report_atlas")):
        try:
            mod = __import__(".".join(path), fromlist=["report_atlas"])
            return mod
        except Exception:
            continue
    return None


def _cssclean():
    """CSS 级联清理模块：剔除被后置同选择器/必然覆盖规则压死的死声明。"""
    for path in (("util", "css_clean"), ("libs.util", "css_clean")):
        try:
            mod = __import__(".".join(path), fromlist=["css_clean"])
            return mod
        except Exception:
            continue
    return None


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
    (re.compile(r"脚本\s*bug\s*/\s*另一法", re.I), "排盘差异 / 另一法"),
    (re.compile(r"脚本\s*bug", re.I), "排盘差异"),
    (re.compile(r"源码自注"), "排盘口径说明"),
    (re.compile(r"源码"), "排盘口径"),
    (re.compile(r"引擎"), "排盘"),
    (re.compile(r"代码输出"), "排盘输出"),
    (re.compile(r"不改代码"), "不改排盘"),
    (re.compile(r"返回空"), "为空"),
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
    (re.compile(r"[（(]\s*(?:\[[^\]]{1,10}\])?\s*(?:txt[\\/]?\s*)?原文(?:\s*原文)?(?:\s*[、，,]\s*[^）)]*)?\s*[）)]"), ""),
    (re.compile(r"\[[^\]]{1,10}\]\s*原文(?:\s*原文)?"), "原文"),
    (re.compile(r"txt[\\/]?\s*原文(?:\s*原文)?"), "原文"),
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
    # 写作约束括注（第二人称 / 连续成段 ≥80 字 等）：只作写作者自检，不进读者版
    (re.compile(r"[（(][^）)]*(?:第二人称|连续成段|≥\s*\d+\s*字|\d+\s*字以上|不少于\s*\d+\s*字)[^）)]*[）)]"), ""),
    (re.compile(r"[（(]\s*(?:依|见|按|据)\s*[）)]"), ""),
    (re.compile(r"--(?:multi|window|seed|time|days)\b(?:\s+\S+)?"), "起盘参数"),
    (re.compile(r"起盘参数"), "起盘条件"),
    (re.compile(r"重跑正确参数后"), "按正确条件重排后"),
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
    # 括注整段被剥掉后常剩「。、。」「，。」「。，」：句读旁的单顿号一律去掉
    s = re.sub(r"[、，]+(?=[。！？；])", "", s)
    s = re.sub(r"(?<=[。！？；])[、，]+", "", s)
    s = re.sub(r"，\s*。", "。", s)
    s = re.sub(r"([。！？；])\1+", r"\1", s)
    s = re.sub(r"([（(])[ \t]+", r"\1", s)
    # 未成对的 markdown 粗体标记（被剥离内容撑断的 `**…**`）：一律去掉，别漏到正文
    s = re.sub(r"\*\*", "", s)
    # 剥掉行内引用/标签后，常在标点前留一个空格（「已单列为 ，」）：收干净
    s = re.sub(r"[ \t]+([，。；、：！？）)」』】》])", r"\1", s)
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
        "content_ir": payload.get("content_ir") or {},
        "cross_facts": payload.get("cross_facts") or {},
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
    # 并列题名（如「结论 / 依据 / 置信度」）里的「 依据」不是写作指令，斜杠/间隔号收尾时不截。
    if m and not re.search(r"[（(][^）)]*$", m.group(1)) \
            and not m.group(1).rstrip().endswith(("/", "／", "·", "|", "｜")):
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
    sub_html = f'<span class="h2-sub">{_e(sub)}</span>' if sub else ""
    return f'<h2><span class="h2-t">{_e(main)}</span>{sub_html}</h2>'


def _h3(text, md=False, level=3):
    """H3 子标题：号 + 题名装进一块实色题牌（图版），括号说明留作右侧副标。"""
    if not md:
        bare = _e(_report_label(text))
        return (f'<h3 class="source-sub"><span class="h3-plate">'
                f'<span class="h3-t">{bare}</span></span></h3>')
    t = _head_text(text, sub=True)
    if level >= 4:
        return f'<h4 class="source-sub2">{_public(t)}</h4>'
    m = _NUM_PREFIX_RE.match(t)
    num = m.group(1) if (m and m.end() < len(t)) else ""
    body = _public(t[m.end():]) if num else t
    mm = re.match(r"^(.+?)[（(]([^）)]{2,})[）)]\s*$", body)
    main, sub = (mm.group(1).strip(), mm.group(2).strip()) if mm else (body, "")
    inner = (f'<span class="h3-n">{_e(num)}</span>' if num else "") + f'<span class="h3-t">{main}</span>'
    sub_html = f'<span class="h3-s">{sub}</span>' if sub else ""
    # 长题（引文式的整句小标题）走浅色题条，免得变成一大块墨底
    plain_len = len(re.sub(r"<[^>]+>", "", main))
    plate_cls = "h3-plate long" if plain_len > 18 else "h3-plate"
    return f'<h3 class="source-sub"><span class="{plate_cls}">{inner}</span>{sub_html}</h3>'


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
    # 梅花：只把生克关系说成人话；互卦/变卦/体卦/用卦是术语与卦名本体
    #（如「互卦乾为天」「变卦天水讼」），不得替换成「过程/结果/你这一方」以免损坏专业表述。
    "梅花": (("用克体", "事压着你"), ("体克用", "你能压住事"), ("用生体", "事来帮你"),
             ("体生用", "你一直往外贴力气"), ("比和", "两边合得上")),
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
    s = re.sub(r"[：:]\s*[；;]+", "：", s)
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
    # 命理三术的结论总结要能收束全文，给到六条；其余术法保持精简。
    pick_limit = 6 if method.startswith(("八字", "紫微", "七政")) else (4 if total() < 950 else 3)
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


_POINT_RE = re.compile(r'^\s*(?:<b>([^<>]{2,20})</b>|([^<>：:\n]{2,20}?))\s*[：:]\s*')
_LONE_LABEL_RE = re.compile(r'^\s*<b>([^<>]{2,14})</b>\s*[：:]\s*$')
_POINT_KEYS = ("结论", "定性", "判词", "综合判断", "术语解读", "术语", "白话",
               "落到你", "套到", "反例", "什么时候算我错", "依据", "证据", "原文",
               "一门深入", "怎么读", "一句话")
_POINT_HEAD_KEYS = ("结论", "定性", "判词", "综合判断", "一句话定性", "术语解读")


def _is_point_label(label):
    """标签是否属于可设计化的导语标签：旧关键词 或 设计系统已收录的语义键。"""
    s = str(label or "").strip()
    if not s:
        return False
    if any(k in s for k in _POINT_KEYS):
        return True
    try:
        ds = _ds()
        if ds is not None:
            _, key = ds.normalize_label(s)
            return key != "default"
    except Exception:
        pass
    return False


_DIVERGE_LABEL_WORDS = ("取谁", "另一说", "各判什么", "降级理由", "本报告取法", "三说并列",
                        "冲突并列", "对撞", "为什么打架", "反面", "托底", "这一组断语")


def _is_card_point_label(label):
    """参与「列表→判断卡」收敛的标签：旧关键词或语义键，但排除分歧/对照专用标签
    （它们必须保留给 art-diverge / art-compare 组件，不改变结构归属）。"""
    s = str(label or "").strip()
    if not s:
        return False
    if any(k in s for k in _POINT_KEYS):
        return True
    if any(w in s for w in _DIVERGE_LABEL_WORDS):
        return False
    try:
        ds = _ds()
        if ds is not None:
            _, key = ds.normalize_label(s)
            return key != "default"
    except Exception:
        pass
    return False


def _label_raw(text):
    """匹配导语标签原文（尚未剥离显式 {key} 后缀）。"""
    m = _POINT_RE.match(text or "")
    if not m:
        return "", "", 0
    raw = (m.group(1) or m.group(2) or "").strip()
    return raw, "", m.end()


def _label_of(text):
    """正文导语 `<b>标签</b>：` → (标签, 正文)。非导语返回空标签。"""
    m = _POINT_RE.match(text or "")
    if not m:
        return "", text or ""
    raw = (m.group(1) or m.group(2)).strip()
    ds = _ds()
    label = ds.normalize_label(raw)[0] if ds is not None else raw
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
    ds = _ds()
    key = "default"
    if ds is not None:
        m = _POINT_RE.match(text or "")
        raw = (m.group(1) or m.group(2) or label) if m else label
        key = ds.normalize_label(raw)[1]
    if not _is_point_label(label) and len(label) > 8:
        return None
    return (f'<p class="source-p point" data-k="{_e(label)}" data-key="{_e(key)}">'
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
        raw = m.group(1) or m.group(2)
        ds = _ds()
        label = ds.normalize_label(raw)[0] if ds is not None else raw
        key = ds.normalize_label(raw)[1] if ds is not None else "default"
        head = (f'<div class="vc-head" data-k="{_e(label)}" data-key="{_e(key)}">'
                f'<span>{_e(label)}</span>'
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
                        if (l := _label_of(_public(x))[0]) and _is_card_point_label(l))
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
            # 「24 分·中等偏上」这类只给得分、不给满分的写法：仍走「名／分／说明」四段，
            # 不落 sb-row.total 的窄格兜底——那一支会把长说明挤进 18mm 列，压字并撑破版面。
            rows.append(f'<div class="sb-row"><div class="sb-top"><span class="sb-name">{name}</span>'
                        f'<span class="sb-num">{_e(score)}</span></div><p>{why}</p></div>')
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


_ST_ICON_RE = re.compile(r"^\s*(✅|✔️?|⚠️?|❌|✕|✖)\s*")
_ST_ICON_TONE = {"✅": "ok", "✔": "ok", "✔️": "ok",
                 "⚠": "warn", "⚠️": "warn",
                 "❌": "bad", "✕": "bad", "✖": "bad"}


def _status_items(items):
    """✅/⚠️/❌ 打头的清单 → 状态行（语气词换成画出来的圆标）。"""
    rows = []
    for x in items or []:
        s = str(x or "")
        m = _ST_ICON_RE.match(s)
        if not m:
            return None
        tone = _ST_ICON_TONE.get(m.group(1).strip(), "warn")
        rest = s[m.end():]
        if rest.startswith("<b>"):
            head, _, body = rest[3:].partition("</b>")
            body = body.lstrip(" 　：:")
        else:
            head, body = "", rest
        rows.append((tone, head, body))
    return rows if len(rows) >= 2 else None


def _status_list_html(rows):
    out = []
    for tone, head, body in rows:
        h = f"<b>{head}</b>" if head else ""
        out.append(f'<div class="st-row {tone}"><span class="st-i"></span>'
                   f'<p>{h}{body}</p></div>')
    return f'<div class="st-list">{"".join(out)}</div>'


_LEAD_RE = re.compile(r"^\s*<b>([^<>]{1,18})</b>\s*(?:([（(][^）)]{0,160}[）)]))?\s*[：:]\s*(.+)$", re.S)


def _lead_html(text):
    """段首「**标题**：正文」或「**标题**（括注）：正文」→ 标题提成小标、正文另起。

    括注（如「（虚岁 49，小限回到命宫丙辰…）」）随正文保留，不再让整段退化成裸文字；
    短标题随后由 report_art._normalize_structures 收敛为 `.source-p.point` 标签点。
    """
    m = _LEAD_RE.match(str(text or ""))
    if not m:
        return ""
    head = (m.group(1) or "").strip()
    if not head or len(head) > 18:
        return ""
    pre = (m.group(2) or "").strip()
    body = (m.group(3) or "").strip()
    tail = (pre + "：" + body) if pre else body
    return (f'<p class="lead-p"><b>{head}</b>'
            f'<span>{tail}</span></p>')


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
        body_plain = re.sub(r"<[^>]+>|&nbsp;|\s", "", str(body or ""))
        if label and not body_plain:
            # 只有标签、正文为空的条目（其后跟着子条目）：做成分组小标题，不留空值块、也不丢标签
            rows.append(f'<div class="def-row def-head"><span class="def-k">{_e(label)}</span></div>')
            continue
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

    def _overview(rows):
        labels = (("foxt", "决定"), ("jade", "修正"), ("blue", "取象"), ("mute", "刻度"))
        counts = {t: sum(len(re.findall(rf'class="imp-tag {t}"', x)) for x in rows) for t, _ in labels}
        total = sum(counts.values())
        if not total:
            return ""
        bar = "".join(f'<i class="{t}" style="flex:{counts[t]}"></i>' for t, _ in labels if counts.get(t))
        legend = "".join(f'<span class="{t}"><i></i>{lab} <b>{counts[t]}</b></span>'
                         for t, lab in labels if counts.get(t))
        return (f'<div class="imp-overview"><div class="imp-ov-main">'
                f'<span class="imp-ov-kicker">影响权重图谱</span>'
                f'<span class="imp-ov-total">共 {total} 项 · 决定与修正逐条展开</span></div>'
                f'<div class="imp-ov-bar">{bar}</div><div class="imp-ov-legend">{legend}</div></div>'
                f'<div class="imp-head"><span>因素 / 盘面事实</span><span>权重</span>'
                f'<span>如何影响本盘</span></div>')

    out = [cap_html, f'<div class="imp-list">{_overview(main)}{"".join(main)}</div>']
    if minor:
        out.append(f'<details class="imp-more"><summary>再看 {len(minor)} 项细节'
                   f'（应期刻度、取象补充与自检记录）</summary>'
                   f'<div class="imp-list">{"".join(minor)}</div></details>')
    return "".join(out)


def _field_cards_html(hnames, body, cell, cap=""):
    """小表（四路取用、三说并列…）→ 逐行卡片：首格当标题，其余「字段—取值」。"""
    fields = [_public(f) for f in hnames[1:]]
    is_metric = ("算法" in fields and any(k in fields for k in ("得分", "结论", "结果")))
    cards = []
    for r in body:
        title = cell(r[0]) if r else ""
        parts = []
        for i in range(1, len(r)):
            if i - 1 >= len(fields):
                continue
            label = fields[i - 1]
            cls = ""
            if is_metric:
                if "算法" in label:
                    cls = " fc-f-algo"
                elif any(k in label for k in ("得分", "分值", "分数")):
                    cls = " fc-f-score"
                elif any(k in label for k in ("结论", "结果", "判定")):
                    cls = " fc-f-result"
            parts.append(f'<div class="fc-f{cls}"><i>{_e(label)}</i>'
                         f'<span>{cell(r[i]) if i < len(r) else ""}</span></div>')
        cards.append(f'<article class="fc"><header><b>{title}</b></header>'
                     f'<div class="fc-body">{"".join(parts)}</div></article>')
    cap_html = f'<p class="tbl-cap">{_e(cap)}</p>' if cap else ""
    grid_cls = "fc-grid fc-metric" if is_metric else "fc-grid"
    return f'{cap_html}<div class="{grid_cls}">{"".join(cards)}</div>'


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
            # 表 → 图：能识别的表型先画成可视组件，识别不了再走下面的表/卡片分支
            _tb = _tables()
            if _tb is not None:
                _heads = [_public(re.sub(r"<[^>]+>", "", str(x))).strip() for x in head]
                _vis = _tb.render(_CUR.get("name"), _heads, body, cell, cap_text)
                if _vis:
                    out.append(_vis)
                    continue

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
            #    四化矩阵（宫（干）/禄/权/科/忌）满盘 12 宫，同样走逐行卡片，不落成普通清单
            _four = all(k in "".join(kv_head) for k in ("禄", "权", "科", "忌"))
            if 3 <= width <= 5 and (2 <= len(body) <= 6 or (_four and len(body) <= 12)) and \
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
            st = _status_items(items)
            if st:
                out.append(_status_list_html(st))
            elif _is_gloss(items):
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
            body_html = None
            mod = _pans()
            if mod is not None:
                body_html = mod.render(_CUR.get("name"), b)
            out.append(body_html if body_html else _CHART_RENDER[typ](b))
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
                           or _step_html(txt) or _point_html(txt) or _lead_html(txt)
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
        except Exception as exc:  # noqa: BLE001
            sys.stderr.write(f"[report] 八字盘图生成失败：{exc}\n")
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
    except Exception as exc:  # noqa: BLE001
        sys.stderr.write(f"[report] 盘图生成失败（{shufa}）：{exc}\n")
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

    np = _plain_parts(doc) if source else {}
    narr = _narrative(np, digest, meta)
    if narr:
        sec("结论总结")
        for h, t in narr:
            if h == "一句话":
                L.append(f"**一句话**：{t}\n")
            elif isinstance(t, list):
                L.append(f"**{h}**：")
                for x in t:
                    L.append(f"- {x}")
                L.append("")
            else:
                L.append(f"**{h}**：{t}\n")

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
body .yao-row{display:grid;grid-template-columns:8mm 20mm minmax(0,1fr) auto auto;
gap:1mm 1.6mm;padding:1.8mm 1.4mm}
body .yao-glyph{gap:1.8mm}
body .yao-lq{font-size:9.4pt}
body .yao-shen{font-size:7.4pt}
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
.yao-row{grid-template-columns:8mm 20mm minmax(0,1fr) auto auto;gap:1mm 1.6mm}
.yao-shen{grid-column:4}
}
/* ===== 逐术主题：已统一并入品牌最新视觉（全部 20 术同一套狐橙 / 青玉 / 朱砂，不再逐术换色） ===== */
/* ===== 逐术盘图 ===== */
.pan-card{position:relative}
.pn-yao{display:grid;gap:1.1mm;width:22mm;max-width:100%;margin:2mm auto 1.6mm}
.pn-yao i{display:flex;gap:1.9mm;height:2.1mm}
.pn-yao i b{flex:1 1 0;background:var(--ink);border-radius:.4mm}
/* 梅花：五卦并置 */
.pn-gua5 .g5-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:1.6mm;padding:3mm}
.pn-gua5 .g5-cell{display:flex;flex-direction:column;align-items:center;padding:2.4mm 1.4mm 2.6mm;
border:1pt solid var(--line2);border-top:2pt solid var(--line2);background:var(--card)}
.pn-gua5 .g5-cell.key{border-top-color:var(--fox);background:var(--fox-soft)}
.pn-gua5 .g5-k{font-size:6.8pt;font-weight:700;letter-spacing:.16em;color:var(--muted)}
.pn-gua5 .g5-hero{font-family:var(--serif);font-size:14pt;font-weight:700;letter-spacing:.06em;
line-height:1.25;color:var(--ink);white-space:nowrap;text-align:center}
.pn-gua5 .g5-hero.len4{font-size:12pt;letter-spacing:.02em}
.pn-gua5 .g5-sub{margin-top:.6mm;font-size:7pt;color:var(--faint);text-align:center}
/* 小六壬：六宫链 */
.pn-wheel6 .w6-row{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:1.4mm;padding:3mm}
.pn-wheel6 .w6-cell{display:flex;flex-direction:column;align-items:center;gap:.8mm;padding:2.6mm 1mm;
border:1pt solid var(--line2);border-radius:1.4mm;background:var(--card)}
.pn-wheel6 .w6-cell b{font-family:var(--serif);font-size:12.5pt;color:var(--ink);letter-spacing:.04em}
.pn-wheel6 .w6-cell span{font-size:6.8pt;color:var(--muted)}
.pn-wheel6 .w6-cell em{font-style:normal;padding:.2mm 1.2mm;border-radius:1mm;
background:var(--fox-soft);color:var(--fox-deep);font-size:6.4pt;font-weight:700}
.pn-wheel6 .w6-cell.hit{border-color:var(--fox)}
.pn-wheel6 .w6-cell.main{background:var(--fox-soft);border-color:var(--fox-deep);
box-shadow:inset 0 2pt 0 var(--fox-deep)}
.pn-wheel6 .w6-route{display:flex;align-items:center;gap:2mm;flex-wrap:wrap;
padding:2.2mm 3mm;border-top:1pt dashed var(--line2);background:var(--paper-deep)}
.pn-wheel6 .w6-step{display:flex;align-items:baseline;gap:1.4mm}
.pn-wheel6 .w6-step i{font-style:normal;font-size:7pt;letter-spacing:.12em;color:var(--faint)}
.pn-wheel6 .w6-step b{font-family:var(--serif);font-size:10pt;color:var(--fox-deep)}
.pn-wheel6 .w6-arrow{color:var(--faint);font-size:8pt}
/* 大六壬：天地盘 + 四课 + 三传 */
.pn-tiandi .td-grid{padding:3mm 3mm 1.6mm}
.pn-tiandi .td-row{display:grid;grid-template-columns:11mm minmax(0,1fr);align-items:center;
margin-bottom:1mm}
.pn-tiandi .td-row i{font-style:normal;font-size:6.8pt;letter-spacing:.1em;color:var(--faint)}
.pn-tiandi .td-cells{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;
border-top:1pt solid var(--line);border-bottom:1pt solid var(--line)}
.pn-tiandi .td-cells span{display:flex;align-items:center;justify-content:center;
padding:1.6mm 0;font-family:var(--serif);font-size:10pt;border-left:.5pt solid var(--line)}
.pn-tiandi .td-cells span:first-child{border-left:0}
.pn-tiandi .td-row.up .td-cells{border-bottom:0;border-top:1.4pt solid var(--ink)}
.pn-tiandi .td-row.up .td-cells span{color:var(--fox-deep);font-weight:700;font-size:11pt}
.pn-tiandi .td-row.god .td-cells span{font-size:8pt;color:var(--muted);padding:1.1mm 0}
.pn-tiandi .td-lessons{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1.6mm;
padding:2mm 3mm;border-top:1pt dashed var(--line2)}
.pn-tiandi .td-lesson{display:flex;align-items:baseline;justify-content:center;gap:.6mm;
padding:1.8mm 0;background:var(--paper-deep);border-radius:1mm}
.pn-tiandi .td-lesson i{font-style:normal;font-size:6.8pt;color:var(--faint);letter-spacing:.08em}
.pn-tiandi .td-lesson b{font-family:var(--serif);font-size:10pt;color:var(--ink)}
.pn-tiandi .td-lesson s{text-decoration:none;color:var(--faint);font-size:8pt}
.pn-tiandi .td-trans{display:flex;gap:2.4mm;padding:2.2mm 3mm 3mm;align-items:center}
.pn-tiandi .td-lab{font-size:6.8pt;letter-spacing:.14em;color:var(--faint)}
.pn-tiandi .td-chain{display:flex;flex:1 1 auto;gap:0}
.pn-tiandi .td-chuan{flex:1 1 0;display:flex;align-items:baseline;gap:1.4mm;padding:1.8mm 2.4mm;
border-left:2pt solid var(--fox);background:var(--fox-soft);margin-right:1.2mm}
.pn-tiandi .td-chuan i{font-style:normal;font-size:6.6pt;color:var(--fox-deep);letter-spacing:.06em}
.pn-tiandi .td-chuan b{font-family:var(--serif);font-size:9pt;color:var(--ink);line-height:1.5}
/* 金口诀：四位竖列 */
.pn-four .f4-col{padding:3mm}
.pn-four .f4-row{display:grid;grid-template-columns:16mm 30mm minmax(0,1fr);align-items:baseline;
gap:3mm;padding:2.6mm 0;border-bottom:.5pt solid var(--line)}
.pn-four .f4-row:first-child{border-top:1.2pt solid var(--ink)}
.pn-four .f4-row:last-child{border-bottom:1.2pt solid var(--line2)}
.pn-four .f4-k{font-size:7.2pt;font-weight:700;letter-spacing:.16em;color:var(--muted)}
.pn-four .f4-v{font-family:var(--serif);font-size:16pt;line-height:1.2;color:var(--ink)}
.pn-four .f4-m{font-size:8pt;color:var(--muted);line-height:1.7}
/* 射覆：三传权重 + 六维 */
.pn-sanxiang .sx-chuans{display:grid;gap:1.4mm;padding:3mm 3mm 2mm}
.pn-sanxiang .sx-chuan{display:grid;grid-template-columns:14mm 18mm minmax(0,1fr) 10mm;
align-items:center;gap:2.4mm;padding:1.8mm 2.4mm;border:1pt solid var(--line2);border-radius:1mm}
.pn-sanxiang .sx-chuan.main{border-color:var(--fox);background:var(--fox-soft)}
.pn-sanxiang .sx-chuan i{font-style:normal;font-size:7pt;color:var(--faint);letter-spacing:.1em}
.pn-sanxiang .sx-chuan b{font-family:var(--serif);font-size:10.4pt;color:var(--ink)}
.pn-sanxiang .sx-bar{display:block;height:1.8mm;background:var(--line);border-radius:1mm;overflow:hidden}
.pn-sanxiang .sx-bar u{display:block;height:100%;background:var(--fox);text-decoration:none}
.pn-sanxiang .sx-chuan em{font-style:normal;font-size:7.4pt;color:var(--fox-deep);text-align:right}
.pn-sanxiang .sx-dims{display:grid;grid-template-columns:1fr 1fr;gap:0 5mm;
padding:2mm 3mm;border-top:1pt dashed var(--line2)}
.pn-sanxiang .sx-dim{display:grid;grid-template-columns:12mm minmax(0,1fr);align-items:baseline;
gap:2mm;padding:1.6mm 0;border-bottom:.5pt dotted var(--line)}
.pn-sanxiang .sx-dim i{font-style:normal;font-size:6.8pt;color:var(--faint);letter-spacing:.1em}
.pn-sanxiang .sx-dim b{font-size:8.6pt;font-weight:600;color:var(--ink2);line-height:1.7}
.pn-sanxiang .sx-dim span{grid-column:2;font-size:8pt;color:var(--muted)}
.pn-sanxiang .sx-tag{font-style:normal;margin-left:1.2mm;padding:.1mm 1mm;border-radius:.8mm;
font-size:6.4pt;font-weight:700}
.pn-sanxiang .sx-tag.t高{background:var(--jade-soft);color:var(--jade-deep)}
.pn-sanxiang .sx-tag.t中{background:var(--fox-soft);color:var(--fox-deep)}
.pn-sanxiang .sx-tag.t低{background:#F2F2F2;color:var(--faint)}
.pn-sanxiang .sx-blind{padding:2mm 3mm 3mm;font-size:8pt;color:var(--muted)}
/* 失物：方位盘 */
.pn-fangwei .fw-wrap{display:grid;grid-template-columns:44mm minmax(0,1fr);gap:4mm;padding:3mm}
.pn-fangwei .fw-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:.8mm;
background:var(--line2);padding:.8mm}
.pn-fangwei .fw-cell{display:flex;align-items:center;justify-content:center;height:13mm;
background:var(--card);font-family:var(--serif);font-size:13pt;color:var(--ink)}
.pn-fangwei .fw-cell.mid{background:var(--paper-deep);color:var(--faint);font-size:9pt}
.pn-fangwei .fw-cell.on{background:var(--fox);color:#fff;font-weight:700}
.pn-fangwei .fw-side{display:flex;flex-direction:column;gap:2mm}
.pn-fangwei .fw-chain{display:flex;align-items:center;flex-wrap:wrap;gap:1.4mm}
.pn-fangwei .fw-step{display:flex;align-items:baseline;gap:1mm;padding:1.2mm 2mm;
border:1pt solid var(--line2);border-radius:1mm}
.pn-fangwei .fw-step.main{border-color:var(--fox);background:var(--fox-soft)}
.pn-fangwei .fw-step i{font-style:normal;font-size:6.6pt;color:var(--faint)}
.pn-fangwei .fw-step b{font-family:var(--serif);font-size:9.6pt;color:var(--ink)}
.pn-fangwei .fw-step em{font-style:normal;font-size:6.6pt;color:var(--fox-deep)}
.pn-fangwei .fw-arrow{color:var(--faint);font-size:7.4pt}
.pn-fangwei .fw-info{display:grid;gap:.8mm;font-size:8pt;color:var(--ink2);line-height:1.7}
/* 测字：米字格 */
.pn-zi .zi-wrap{display:grid;grid-template-columns:34mm minmax(0,1fr);gap:5mm;padding:3.4mm}
.pn-zi .zi-ge{position:relative;display:flex;align-items:center;justify-content:center;
width:34mm;height:34mm;border:1.4pt solid var(--fox-deep);
background-color:var(--card);
background-image:linear-gradient(45deg,transparent calc(50% - .2pt),var(--line2) calc(50% - .2pt),var(--line2) calc(50% + .2pt),transparent calc(50% + .2pt)),linear-gradient(-45deg,transparent calc(50% - .2pt),var(--line2) calc(50% - .2pt),var(--line2) calc(50% + .2pt),transparent calc(50% + .2pt))}
.pn-zi .zi-ge::before,.pn-zi .zi-ge::after{content:"";position:absolute;background:var(--line2)}
.pn-zi .zi-ge::before{left:50%;top:0;bottom:0;width:.5pt}
.pn-zi .zi-ge::after{top:50%;left:0;right:0;height:.5pt}
.pn-zi .zi-ge b{position:relative;z-index:1;font-family:var(--serif);font-size:34pt;
line-height:1;color:var(--ink);font-weight:600}
.pn-zi .zi-lines{display:grid;gap:0}
.pn-zi .zi-row{display:grid;grid-template-columns:14mm minmax(0,1fr);gap:2.4mm;
padding:1.8mm 0;border-bottom:.5pt solid var(--line)}
.pn-zi .zi-row:first-child{border-top:1.2pt solid var(--ink)}
.pn-zi .zi-row i{font-style:normal;font-size:7pt;color:var(--faint);letter-spacing:.1em}
.pn-zi .zi-row span{font-size:8.8pt;line-height:1.75;color:var(--ink2)}
/* 相术：三停竖段 */
.pn-santing .st-col{padding:3mm}
.pn-santing .st-band{display:grid;grid-template-columns:16mm minmax(0,1fr);gap:3mm;
padding:2.6mm 0;border-bottom:.5pt solid var(--line)}
.pn-santing .st-band:first-child{border-top:1.2pt solid var(--ink)}
.pn-santing .st-tag{font-family:var(--serif);font-size:10.5pt;color:var(--fox-deep);letter-spacing:.1em}
.pn-santing .st-body b{display:block;font-size:8.6pt;color:var(--ink);margin-bottom:.8mm}
.pn-santing .st-body ul{margin:0;padding-left:3.4mm}
.pn-santing .st-body li{font-size:8.2pt;line-height:1.8;color:var(--ink2)}
/* 合婚：两造对照 */
.pn-compare .cp-tbl{width:100%;border-collapse:collapse;margin:0}
.pn-compare .cp-tbl thead th{padding:2.2mm 3mm;font-size:7.4pt;letter-spacing:.16em;
color:var(--muted);border-bottom:1.2pt solid var(--ink);text-align:center;background:transparent}
.pn-compare .cp-tbl thead th:first-child{text-align:left}
.pn-compare .cp-tbl tbody th{background:transparent}
.pn-compare .cp-tbl thead th:nth-child(2){color:var(--fox-deep)}
.pn-compare .cp-tbl thead th:nth-child(3){color:var(--jade-deep)}
.pn-compare .cp-tbl tbody th{width:20mm;padding:2.2mm 3mm;font-size:7.4pt;color:var(--muted);
font-weight:700;letter-spacing:.06em;border-bottom:.5pt solid var(--line)}
.pn-compare .cp-tbl tbody td{padding:2.2mm 3mm;font-family:var(--serif);font-size:9.6pt;
color:var(--ink);border-bottom:.5pt solid var(--line);text-align:center;width:38%}
.pn-compare .cp-tbl td.same{color:var(--fox-deep)}
.pn-compare .cp-tbl tr.cp-total td{padding:2.6mm 3mm;background:var(--fox-soft);
font-family:var(--serif);font-size:10pt;font-weight:700;color:var(--fox-deep);text-align:left}
/* 择日：十二时辰轴 */
.pn-hours .hr-head{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.4mm;padding:3mm}
.pn-hours .hr-h{display:flex;flex-direction:column;gap:.8mm;padding:1.8mm 2.2mm;
background:var(--paper-deep);border-radius:1mm}
.pn-hours .hr-h i{font-style:normal;font-size:6.6pt;letter-spacing:.14em;color:var(--faint)}
.pn-hours .hr-h b{font-family:var(--serif);font-size:10.5pt;color:var(--ink)}
.pn-hours .hr-axis{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));
gap:.6mm;margin:0 3mm 3mm;background:var(--line2);border:1pt solid var(--line2)}
.pn-hours .hr-c{display:flex;flex-direction:column;align-items:center;gap:.8mm;
padding:2.2mm 0;background:var(--card)}
.pn-hours .hr-c b{font-family:var(--serif);font-size:11pt;color:var(--ink)}
.pn-hours .hr-c span{font-size:7.4pt;color:var(--faint)}
.pn-hours .hr-c.bad{background:#FBEFEC}
.pn-hours .hr-c.bad span{color:var(--cinnabar)}
.pn-hours .hr-c.good{background:var(--jade-soft)}
.pn-hours .hr-c.good span{color:var(--jade-deep)}
/* 太乙：十六宫环 */
.pn-ring .rn-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:.8mm;
padding:3mm;background:transparent}
.pn-ring .rn-cell{display:flex;flex-direction:column;align-items:center;justify-content:center;
gap:.6mm;min-height:13mm;background:var(--card);border:1pt solid var(--line);
font-family:var(--serif);font-size:11pt;color:var(--ink)}
.pn-ring .rn-cell.void{border-color:transparent;background:var(--paper-deep)}
.pn-ring .rn-cell.mid{background:var(--paper-deep);color:var(--faint)}
.pn-ring .rn-cell.hot{background:var(--fox-soft);border-color:var(--fox);color:var(--fox-deep)}
.pn-ring .rn-cell em{font-style:normal;font-size:6.4pt;color:var(--fox-deep);letter-spacing:.06em}
/* 八字：四柱竖排 */
.pn-sizhu .sz-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;padding:3mm}
.pn-sizhu .sz-pillar{display:flex;flex-direction:column;align-items:center;padding:2.4mm 2mm 3mm;
border-left:.5pt solid var(--line)}
.pn-sizhu .sz-pillar:first-child{border-left:0}
.pn-sizhu .sz-pillar.day{background:var(--fox-soft)}
.pn-sizhu .sz-k{font-size:6.8pt;letter-spacing:.18em;color:var(--faint)}
.pn-sizhu .sz-ss{margin-top:1mm;font-size:7.4pt;color:var(--fox-deep);font-weight:700}
.pn-sizhu .sz-gz{margin:1.4mm 0 2mm;font-family:var(--serif);font-size:21pt;
line-height:1.18;color:var(--ink);text-align:center;letter-spacing:.04em}
.pn-sizhu .sz-line{display:flex;gap:1.6mm;align-items:baseline;width:100%;
padding:.7mm 0;border-top:.5pt dotted var(--line)}
.pn-sizhu .sz-line i{font-style:normal;font-size:6.4pt;color:var(--faint);letter-spacing:.06em;width:8mm}
.pn-sizhu .sz-line span{flex:1 1 auto;font-size:8pt;color:var(--ink2);text-align:right}
/* 投资：时间轴 */
.pn-timeline .tl-axis{padding:2.6mm 3mm 0;font-size:9pt;font-weight:700;color:var(--fox-deep)}
.pn-timeline .tl-track{display:flex;align-items:center;gap:0;padding:2.4mm 3mm}
.pn-timeline .tl-tick{flex:1 1 0;position:relative;padding-top:2.6mm}
.pn-timeline .tl-tick::before{content:"";position:absolute;left:0;right:0;top:0;height:1pt;
background:var(--line2)}
.pn-timeline .tl-tick::after{content:"";position:absolute;left:0;top:-.6mm;width:2.2mm;height:2.2mm;
border-radius:50%;background:var(--fox)}
.pn-timeline .tl-tick b{font-size:8pt;color:var(--ink)}
.pn-timeline .tl-rows{display:grid;gap:0;padding:0 3mm 3mm}
.pn-timeline .tl-row{display:grid;grid-template-columns:14mm minmax(0,1fr);gap:2.6mm;
padding:1.8mm 0;border-bottom:.5pt solid var(--line)}
.pn-timeline .tl-row i{font-style:normal;font-size:7pt;color:var(--faint);letter-spacing:.08em}
.pn-timeline .tl-row span{font-size:8.6pt;line-height:1.75;color:var(--ink2)}
/* 天文占：象目条 */
.pn-xiang .tw-list{padding:2mm 3mm 3mm}
.pn-xiang .tw-item{display:grid;grid-template-columns:10mm minmax(0,1fr);gap:3mm;
padding:2.4mm 0;border-bottom:.5pt solid var(--line)}
.pn-xiang .tw-item:first-child{border-top:1.2pt solid var(--ink)}
.pn-xiang .tw-no{font-family:var(--serif);font-size:13pt;color:var(--fox-deep);line-height:1}
.pn-xiang .tw-body b{display:block;font-size:9pt;color:var(--ink);line-height:1.7;font-weight:700}
.pn-xiang .tw-body span{display:block;margin-top:.8mm;font-size:8.2pt;color:var(--muted);line-height:1.75}
/* 七政：十二宫横带 */
.pn-band12 .bd-head{display:flex;align-items:baseline;gap:2.6mm;margin:3mm 3mm 0;padding:2.2mm 2.6mm;
background:var(--fox-soft);border-left:2pt solid var(--fox-deep)}
.pn-band12 .bd-head i{font-style:normal;font-size:7.2pt;letter-spacing:.14em;color:var(--fox-deep)}
.pn-band12 .bd-head span{font-size:8.6pt;color:var(--ink2);line-height:1.7}
.pn-band12 .bd-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:.6mm;
margin:0 3mm 3mm;background:var(--line2);border:1pt solid var(--line2);border-top:0}
.pn-band12 .bd-cell{display:flex;flex-direction:column;gap:.5mm;padding:2mm 1.6mm;background:var(--card)}
.pn-band12 .bd-cell b{font-family:var(--serif);font-size:8.6pt;color:var(--ink);letter-spacing:.02em}
.pn-band12 .bd-cell span{font-size:7pt;color:var(--muted);line-height:1.6}
/* 通用属性盘 */
.pn-kv .kvp{padding:3mm}
.pn-kv .kvp-h{margin:2mm 0 1mm;font-size:7.4pt;font-weight:700;letter-spacing:.14em;color:var(--fox-deep)}
.pn-kv .kvp-h:first-child{margin-top:0}
.pn-kv .kvp-r{display:grid;grid-template-columns:24mm minmax(0,1fr);gap:3mm;padding:1.8mm 0;
border-bottom:.5pt solid var(--line)}
.pn-kv .kvp-r i{font-style:normal;font-size:7.4pt;color:var(--muted);letter-spacing:.08em}
.pn-kv .kvp-r span{font-size:8.8pt;color:var(--ink2);line-height:1.75}
.pn-compare .cp-tbl thead th:first-child{width:20mm}
.pn-zi .zi-ge b{display:block;text-align:center}
/* ===== 表 → 图：表型可视组件 ===== */
.tb{margin:2mm 0 5mm}
.tb-cap{margin:3mm 0 1.8mm;font-size:7.6pt;font-weight:700;letter-spacing:.16em;color:var(--fox-deep)}
/* 神煞云：按类目分组，吉凶落色点，位置做徽标 */
.tb-ss{display:flex;flex-direction:column;gap:2.4mm}
.tb-ss-grp{display:grid;grid-template-columns:22mm minmax(0,1fr);gap:3mm;align-items:start}
.tb-ss-grp.no-cat{grid-template-columns:minmax(0,1fr)}
.tb-ss-grp.no-cat .tb-ss-list{padding-left:0;border-left:0}
.tb-ss-cat{padding-top:2mm;font-family:var(--serif);font-size:9pt;color:var(--fox-deep);
letter-spacing:.06em;text-align:right;line-height:1.5}
.tb-ss-list{display:flex;flex-direction:column;gap:1.2mm;padding-left:3.4mm;
border-left:1pt solid var(--line2)}
.tb-ss-item{display:grid;grid-template-columns:2.4mm 27mm minmax(0,1fr);gap:2.4mm;
align-items:baseline;padding:1.8mm 2.6mm;background:var(--card);border-radius:1.4mm}
.tb-ss-item>i{width:2mm;height:2mm;border-radius:50%;background:var(--fox);align-self:center}
.tb-ss-item.ji>i{background:var(--jade-deep)}
.tb-ss-item.xiong>i{background:var(--cinnabar)}
.tb-ss-name{font-family:var(--serif);font-size:10pt;color:var(--ink);line-height:1.5}
.tb-ss-meta{display:flex;flex-wrap:wrap;gap:.6mm 4mm}
.tb-ss-meta span{font-size:8pt;color:var(--muted);line-height:1.7}
.tb-ss-meta i{width:auto;height:auto;border-radius:0;background:none;font-style:normal;
font-size:6.4pt;color:var(--faint);margin-right:1mm;align-self:baseline}
.tb-ss-pos{flex:0 0 auto;font-style:normal;padding:.3mm 1.6mm;border-radius:1mm;
background:var(--paper-deep);color:var(--ink2);font-size:7pt}
.tb-ss-item.ji{box-shadow:inset 2.2pt 0 0 var(--jade-deep)}
.tb-ss-item.xiong{box-shadow:inset 2.2pt 0 0 var(--cinnabar)}
.tb-ss-item.zhong{box-shadow:inset 2.2pt 0 0 var(--fox)}
/* 运程轴：一格一步，序号+名+年龄+年 + 属性 */
/* 运程轴：左侧一条时间轴，圆点为节点，右侧「干支 + 年份」起头、观察点逐行排在轴后 */
.tb-jr{display:grid;grid-template-columns:1fr;gap:0;position:relative;
padding-left:13mm;border-top:1.6pt solid var(--ink)}
.tb-jr::before{content:"";position:absolute;left:7.6mm;top:3mm;bottom:3mm;
width:.8pt;background:var(--line2)}
.tb-jr-node{position:relative;padding:2.8mm 0 3mm;border-bottom:.5pt solid var(--line)}
.tb-jr-node:last-child{border-bottom:0}
.tb-jr-node::before{content:"";position:absolute;left:-7mm;top:4.4mm;width:3.2mm;height:3.2mm;
border-radius:50%;background:var(--paper);border:1.4pt solid var(--fox)}
.tb-jr-node.ji::before{border-color:var(--jade-deep)}
.tb-jr-node.xiong::before{border-color:var(--cinnabar)}
.tb-jr-node.ji::after,.tb-jr-node.xiong::after{content:"";position:absolute;left:-6mm;
top:5.4mm;width:1.2mm;height:1.2mm;border-radius:50%;background:currentColor}
.tb-jr-node.ji::after{color:var(--jade-deep)}
.tb-jr-node.xiong::after{color:var(--cinnabar)}
.tb-jr-no{position:absolute;left:-12mm;top:4.9mm;width:4.6mm;text-align:right;
font-family:var(--num);font-size:6.8pt;letter-spacing:.04em;color:var(--faint)}
.tb-jr-card{display:block;background:transparent}
.tb-jr-card b{font-family:var(--serif);font-size:11.6pt;line-height:1.4;color:var(--ink)}
.tb-jr-age{margin-left:3mm;font-style:normal;font-size:8.4pt;font-weight:700;color:var(--fox-deep)}
.tb-jr-year{margin-left:2.6mm;font-family:var(--num);font-style:normal;font-size:8.6pt;
letter-spacing:.04em;color:var(--muted)}
.tb-jr-meta{display:flex;flex-wrap:wrap;gap:.8mm 6mm;margin-top:1.2mm}
.tb-jr-meta span{display:inline-flex;align-items:baseline;gap:1.8mm;
font-size:8.2pt;line-height:1.8;color:var(--ink2)}
.tb-jr-meta i{font-style:normal;font-size:6.4pt;letter-spacing:.12em;
color:var(--faint);white-space:nowrap}
/* 优先级 / 方位条 */
.tb-rks{display:flex;flex-direction:column;gap:1.4mm}
.tb-rk{display:grid;grid-template-columns:9mm 24mm minmax(0,1fr);gap:3mm;align-items:baseline;
padding:2.2mm 2.8mm;background:var(--card);border-radius:1.4mm;
box-shadow:inset 2.4pt 0 0 var(--fox)}
.tb-rk-no{font-family:var(--num);font-size:9pt;letter-spacing:.08em;color:var(--fox-deep)}
.tb-rk-where{font-family:var(--serif);font-size:13pt;color:var(--ink)}
.tb-rk-meta{display:flex;flex-wrap:wrap;gap:1mm 4mm}
.tb-rk-meta span{font-size:8pt;color:var(--ink2);line-height:1.7}
.tb-rk-meta i{font-style:normal;margin-right:1mm;font-size:6.4pt;color:var(--faint)}
/* 密表 → 记录卡：一行一卡，首格当卡头 */
.tb-rcs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2mm;align-items:start}
.tb-rc{display:flex;flex-direction:column;gap:1.6mm;padding:2.4mm 2.8mm 2.6mm;
background:var(--card);border-radius:1.4mm}
.tb-rc-k{padding-bottom:1.4mm;border-bottom:.5pt solid var(--line);font-family:var(--serif);
font-size:11pt;color:var(--ink)}
.tb-rc-body{display:grid;grid-template-columns:1fr 1fr;gap:1.2mm 4mm}
.tb-rc-body span{font-size:8pt;color:var(--ink2);line-height:1.7}
.tb-rc-body i{display:block;font-style:normal;font-size:6.4pt;letter-spacing:.08em;color:var(--faint)}
/* 键值 / 术语 → 定义阵：标签在上、取值在下，两列排 */
.tb-kv{display:grid;grid-template-columns:repeat(auto-fit,minmax(58mm,1fr));gap:0 6mm}
.tb-kv-item{display:flex;flex-direction:column;gap:.8mm;padding:2.2mm 0 2.6mm;
border-top:1pt solid var(--line2)}
.tb-kv-item i{font-style:normal;font-size:6.8pt;font-weight:700;letter-spacing:.16em;
color:var(--fox-deep)}
.tb-kv-item b{font-family:var(--serif);font-size:10pt;font-weight:600;color:var(--ink);line-height:1.6}
.tb-kv-note{margin-top:.8mm;font-size:8pt;color:var(--muted);line-height:1.7}
/* 判定表 → 判定卡：一行一判，判定落色标 */
.tb-vds{display:flex;flex-direction:column;gap:1.6mm}
.tb-vd{display:flex;flex-direction:column;gap:1.6mm;padding:2.4mm 2.8mm 2.6mm;
background:var(--card);border-radius:1.4mm}
.tb-vd.ji{box-shadow:inset 2.4pt 0 0 var(--jade-deep)}
.tb-vd.xiong{box-shadow:inset 2.4pt 0 0 var(--cinnabar)}
.tb-vd.zhong{box-shadow:inset 2.4pt 0 0 var(--fox)}
.tb-vd-h{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;
flex-wrap:wrap;row-gap:1mm;padding-bottom:1.4mm;border-bottom:.5pt solid var(--line)}
.tb-vd-h b{font-family:var(--serif);font-size:10.5pt;color:var(--ink)}
.tb-vd-badge{flex:0 1 auto;min-width:0;overflow-wrap:anywhere;font-style:normal;
padding:.4mm 2mm;border-radius:1mm;background:var(--paper-deep);color:var(--ink2);
font-size:7.2pt;font-weight:700}
@media screen and (max-width:760px){
.pn-gua5 .g5-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:1.2mm;padding:2mm}
.pn-wheel6 .w6-row{grid-template-columns:repeat(3,minmax(0,1fr));gap:1mm;padding:2mm}
.pn-tiandi .td-cells span{font-size:8pt;padding:1.2mm 0}
.pn-tiandi .td-lessons{grid-template-columns:1fr 1fr}
.pn-four .f4-row{grid-template-columns:12mm 20mm minmax(0,1fr);gap:2mm}
.pn-sanxiang .sx-dims{grid-template-columns:1fr}
.pn-fangwei .fw-wrap{grid-template-columns:1fr;gap:2.4mm}
.pn-zi .zi-wrap{grid-template-columns:24mm minmax(0,1fr);gap:3mm}
.pn-zi .zi-ge{width:24mm;height:24mm}
.pn-zi .zi-ge b{font-size:24pt}
.pn-hours .hr-head{grid-template-columns:1fr 1fr}
.pn-hours .hr-axis{grid-template-columns:repeat(6,minmax(0,1fr))}
.pn-ring .rn-grid{grid-template-columns:repeat(5,1fr);gap:.5mm}
.pn-sizhu .sz-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
.pn-sizhu .sz-pillar:nth-child(3){border-left:0}
.pn-band12 .bd-grid{grid-template-columns:repeat(3,minmax(0,1fr))}
.pn-kv .kvp-r{grid-template-columns:20mm minmax(0,1fr);gap:2mm}
.tb-ss-grp{grid-template-columns:1fr;gap:1.2mm}
.tb-ss-cat{text-align:left;padding-top:0}
.tb-ss-item b{flex:0 0 22mm;font-size:9pt}
.tb-rcs{grid-template-columns:1fr}
.tb-jr{padding-left:11mm}
.tb-jr::before{left:6.4mm}
.tb-jr-node::before{left:-6mm;width:3mm;height:3mm}
.tb-jr-node.ji::after,.tb-jr-node.xiong::after{left:-5.1mm;width:1.1mm;height:1.1mm}
.tb-jr-no{left:-10mm;width:4.2mm}
.tb-jr-meta{gap:.6mm 4mm}
.tb-rk{grid-template-columns:7mm 18mm minmax(0,1fr);gap:2mm}
}
/* ===== 正文版式：章题 / 子标题 / 导语 / 原文白话 / 状态清单 / 影响总表 ===== */
/* 章题：书口式三行牌——朱色小字「第 N 章」压顶，衬线大题居中，双线短记收口 */
h2{display:block;margin:13mm 0 6mm;padding:0;border:0;
font-family:var(--serif);font-size:16pt;font-weight:700;letter-spacing:.06em;
color:var(--ink);line-height:1.42}
h2::before{content:"第 " counter(sec,cjk-ideographic) " 章";display:block;
width:auto;height:auto;flex:none;padding:0;border-radius:0;background:none;box-shadow:none;
margin:0 0 2.4mm;font-family:var(--sans);font-size:7.4pt;font-weight:700;
letter-spacing:.34em;color:var(--fox-deep);line-height:1}
h2::after{content:"";display:block;width:23mm;height:1mm;margin:3.2mm 0 0;
border-top:1.6pt solid var(--ink);border-bottom:.6pt solid var(--fox)}
h2 .h2-t{display:block}
h2 .h2-sub{display:block;margin-top:1.8mm;font-family:var(--sans);
font-size:8.2pt;font-weight:400;color:var(--muted);letter-spacing:.02em;line-height:1.7}
/* 子标题：墨色题牌（右端斜切）+ 一道术色引线接到副标，整块像一枚书签 */
h3.source-sub{display:flex;align-items:center;flex-wrap:wrap;gap:0 3mm;
margin:7.4mm 0 3.2mm;padding:0;border:0;font-family:var(--serif);font-size:12pt;
font-weight:700;color:var(--ink);line-height:1.5}
h3:not(.source-sub){margin:6mm 0 2.4mm;padding-left:3.6mm;border-left:2.4pt solid var(--fox);
font-family:var(--serif);font-size:11.4pt;font-weight:700;color:var(--ink);line-height:1.7}
.source-sub .h3-plate{display:inline-flex;align-items:baseline;gap:2.6mm;
padding:1.7mm 5.6mm 1.7mm 2.8mm;background:var(--ink);color:var(--paper);
clip-path:polygon(0 0,100% 0,calc(100% - 2.6mm) 100%,0 100%)}
.source-sub .h3-n{flex:0 0 auto;min-width:0;padding:0;border:0;border-radius:0;background:none;
font-family:var(--num);font-size:7.2pt;font-weight:700;
letter-spacing:.1em;color:var(--paper);opacity:.72}
.source-sub .h3-t{font-family:var(--serif);font-size:11.8pt;font-weight:700;
color:var(--paper);letter-spacing:.06em;line-height:1.35}
/* 长题：改成浅色题条 + 一道墨色左标，不再压一整块墨底 */
.source-sub .h3-plate.long{align-items:baseline;padding:1.4mm 3.2mm 1.5mm 2.6mm;
background:var(--paper-deep);border-left:2.6pt solid var(--ink);clip-path:none}
.source-sub .h3-plate.long .h3-n{color:var(--ink);opacity:.5}
.source-sub .h3-plate.long .h3-t{color:var(--ink2);font-size:10.8pt;line-height:1.7}
.source-sub .h3-s{order:2;display:inline-flex;align-items:center;gap:2.4mm;margin-left:auto;
flex:0 1 auto;font-family:var(--sans);font-size:7.4pt;font-weight:400;
color:var(--muted);letter-spacing:.04em}
.source-sub .h3-s::before{content:"";flex:0 0 auto;width:10mm;border-top:.5pt solid var(--line2)}
h4.source-sub2{margin:4.4mm 0 1.6mm;padding-left:3.4mm;border-left:1.6pt solid var(--line2);
font-family:var(--serif);font-size:9.8pt;font-weight:700;color:var(--ink2);line-height:1.8}
/* 分组小标：短横 + 窄字距 + 发丝线，替掉圆点 */
p.grp-label{display:flex;align-items:center;gap:2.8mm;margin:5mm 0 2.2mm;
padding:0;font-family:var(--sans);font-size:7.8pt;font-weight:700;
letter-spacing:.2em;color:var(--fox-deep)}
p.grp-label::before{content:"";flex:0 0 auto;width:6mm;height:1.4pt;background:var(--fox)}
p.grp-label::after{content:"";flex:1 1 auto;border-top:.5pt solid var(--line2)}
/* 导语块：标签退到页边窄列，竖发丝线分栏，不再用胶囊底 */
.source-p.point{position:relative;margin:0 0 3.8mm;padding-left:12mm}
.source-p.point::before{content:"";position:absolute;left:8.6mm;top:.8mm;bottom:.8mm;
width:.6pt;background:var(--line2)}
.source-p.point .p-label{position:absolute;left:0;top:.4mm;width:7.4mm;padding:0;
border:0;border-radius:0;background:none;text-align:left;font-size:6.6pt;
font-weight:700;letter-spacing:.12em;line-height:1.45}
.source-p.point[data-k] .p-label{background:none;padding:0;border-radius:0}
/* 术语卡头：去掉渐变，压成纸色一条 */
.vc-head{background:var(--paper-deep)}
.vc-head[data-k*="术语"]{background:var(--paper-deep)}
/* 封面一句话结论：左侧竖排朱底签条，右侧衬线论断 */
.cover-verdict{display:grid;grid-template-columns:13mm minmax(0,1fr);gap:0;align-items:stretch;
margin:7mm 0 0;padding:0;background:transparent;border:0;border-radius:0;box-shadow:none}
.cover-verdict .cv-l{display:flex;align-items:center;justify-content:center;
writing-mode:vertical-rl;text-orientation:upright;width:13mm;padding:3mm 0;
background:var(--fox);color:#fff;font-family:var(--serif);font-size:8.2pt;
font-weight:700;letter-spacing:.18em}
.cover-verdict .cv-v{margin:0;padding:3.4mm 0 3.4mm 5mm;font-family:var(--serif);
font-size:13.4pt;font-weight:600;line-height:1.9;color:var(--ink);letter-spacing:.01em}
/* 盘眼：图版式表头 + 五格带——首格做「主项」加深，其余格以发丝线分栏，上下各一条版线 */
.pan-essence{margin:0 0 5.4mm;padding:0;border:0;border-radius:0;box-shadow:none;background:transparent}
.pe-title{display:flex;align-items:center;gap:2.6mm;margin:0 0 2.6mm;
font-family:var(--serif);font-size:10.4pt;font-weight:700;color:var(--ink);letter-spacing:.16em}
.pe-title::before{content:"";flex:0 0 auto;width:3.4mm;height:3.4mm;background:var(--fox);
transform:rotate(45deg)}
.pe-title small{margin-left:auto;font-family:var(--sans);font-size:7.2pt;font-weight:500;
color:var(--muted);letter-spacing:.03em}
.pe-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(28mm,1fr));gap:0;
border-top:1.6pt solid var(--ink);border-bottom:.5pt solid var(--line2)}
.pe-item{min-width:0;padding:3.2mm 3mm 3.4mm;border-top:0;background:transparent}
.pe-item+.pe-item{border-left:.5pt solid var(--line)}
.pe-item:first-child{background:var(--paper-deep)}
.pe-item span{display:block;margin-bottom:1.2mm;font-size:6.6pt;font-weight:700;
letter-spacing:.18em;color:var(--muted)}
.pe-item b{display:block;font-family:var(--serif);font-size:9pt;font-weight:700;
line-height:1.7;color:var(--ink);overflow-wrap:anywhere}
.pe-item:first-child b{font-size:11pt;line-height:1.55;color:var(--fox-deep)}
/* 封面三联：术法 / 占期 / 置信——版心三栏，小方标记 + 衬线读数，栏间一道发丝线 */
.kpi-row{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;
border-top:1.6pt solid var(--ink);border-bottom:.5pt solid var(--line2)}
.kpi{padding:3.4mm 3.6mm 3.8mm;background:transparent;border:0;border-radius:0;box-shadow:none}
.kpi+.kpi{border-left:.5pt solid var(--line)}
.kpi .l{display:flex;align-items:center;gap:2mm;margin:0;font-size:6.6pt;font-weight:700;
letter-spacing:.2em;color:var(--muted)}
.kpi .l::before{content:"";flex:0 0 auto;width:2.6mm;height:2.6mm;background:var(--fox)}
.kpi .v{margin-top:1.6mm;font-family:var(--serif);font-size:12.4pt;font-weight:700;
line-height:1.4;color:var(--ink);letter-spacing:.01em}
.kpi .s{margin-top:1mm;font-size:6.6pt;color:var(--faint);letter-spacing:.06em;line-height:1.5}
/* 结论总结：判词图版——双线版框 + 朱印「判」+ 问事签条 + 朱笔一句话 + 左标右文的分栏条目 */
.final-verdict{position:relative;margin:2mm 0 6mm;padding:7.6mm 7mm 6mm;
background:var(--paper);border:1.4pt solid var(--ink);border-radius:0;box-shadow:none}
.final-verdict::before{content:"";position:absolute;inset:1.6mm;
border:.5pt solid var(--line2);pointer-events:none}
.final-verdict::after{content:"判";position:absolute;right:6.6mm;top:-4.2mm;
width:11mm;height:11mm;display:flex;align-items:center;justify-content:center;
background:var(--cinnabar);color:#fff;font-family:var(--serif);font-size:11.5pt;
font-weight:700;line-height:1;transform:rotate(-3deg)}
.final-verdict .fv-ask{display:grid;grid-template-columns:auto minmax(0,1fr);gap:3.4mm;
align-items:start;margin:0 0 5mm;padding:0 0 4.4mm;
border-bottom:.5pt dashed var(--line2);font-size:9.2pt;line-height:1.9;color:var(--ink2)}
.final-verdict .fv-ask span{display:inline-block;margin:0;padding:.7mm 2mm;
background:var(--paper-deep);border:.5pt solid var(--line2);border-radius:0;
font-size:6.8pt;font-weight:700;letter-spacing:.16em;color:var(--muted)}
.final-verdict .fv-main{position:relative;margin:0 0 5.4mm;padding:.4mm 0 .4mm 6.4mm;
font-family:var(--serif);font-size:13.4pt;font-weight:700;line-height:1.95;color:var(--ink)}
.final-verdict .fv-main::before{content:"";position:absolute;left:0;top:1.2mm;bottom:1.2mm;
width:2.4mm;background:var(--cinnabar)}
.final-verdict .fv-part{display:grid;grid-template-columns:24mm minmax(0,1fr);gap:0 5mm;
align-items:start;margin:0;padding:4.2mm 0;border-top:.6pt solid var(--line)}
.final-verdict .fv-part:first-of-type{border-top:0;padding-top:0}
.final-verdict .fv-part .fv-h{grid-column:1;position:relative;margin:0;padding:1.6mm 0 0;
font-family:var(--serif);font-size:8.8pt;font-weight:700;color:var(--fox-deep);
letter-spacing:.14em;line-height:1.6}
.final-verdict .fv-part .fv-h::before{content:"";position:absolute;left:0;top:0;
width:4.2mm;height:1.4pt;background:var(--fox)}
.final-verdict .fv-part .fv-t{grid-column:2;margin:0;font-size:9.6pt;line-height:2;color:var(--ink)}
.final-verdict .fv-part .fv-ul{grid-column:2;list-style:none;margin:0;padding:0}
.final-verdict .fv-part .fv-ul li{position:relative;margin:0;padding:1.5mm 0 1.5mm 5mm;
font-size:9.2pt;line-height:1.9;color:var(--ink2);border-bottom:.5pt dotted var(--line)}
.final-verdict .fv-part .fv-ul li:last-child{border-bottom:0}
.final-verdict .fv-part .fv-ul li::before{content:"";position:absolute;left:.6mm;top:3.4mm;
width:2mm;height:2mm;background:var(--fox);transform:rotate(45deg)}
/* 段首小标：把「**白话（落到你身上）**：…」拆成小标 + 正文 */
.lead-p{margin:0 0 3.8mm}
.lead-p b{display:block;margin-bottom:1.2mm;font-family:var(--serif);font-size:9.8pt;
font-weight:700;color:var(--fox-deep);letter-spacing:.04em;line-height:1.6}
.lead-p b::before{content:"";display:inline-block;width:4.2mm;height:1.3pt;
background:var(--fox);margin-right:2mm;vertical-align:.9mm}
.lead-p span{display:block;font-size:9.4pt;line-height:1.96;color:var(--ink2)}
/* 逐句白话：原文一句接白话一句，两段各自一条竖标（原文用术色、白话用青玉） */
.gloss{margin:2.2mm 0 4.6mm;padding-left:0;border-left:0}
.gl-row{padding:0;border-bottom:.5pt solid var(--line)}
.gl-row:last-child{border-bottom:0}
.gl-q{margin:0;padding:2.8mm 0 1.4mm 4.6mm;border-left:2.4pt solid var(--fox);
border-radius:0;background:transparent;font-family:var(--serif);font-size:10.6pt;
font-weight:600;line-height:1.8;color:var(--ink)}
.gl-q:empty{display:none}
.gl-a{margin:0;padding:0 0 3mm 4.6mm;border-left:2.4pt solid var(--jade);
font-size:9.1pt;line-height:1.92;color:var(--ink2)}
/* 状态清单：用画出来的圆标 + 横线行，不再出现表情符号 */
.st-list{display:grid;gap:0;margin:2.6mm 0 4.6mm;border-top:1.4pt solid var(--ink)}
.st-row{display:grid;grid-template-columns:7mm minmax(0,1fr);gap:3.6mm;align-items:start;
padding:3mm 0;border-bottom:.5pt solid var(--line)}
.st-i{position:relative;display:block;width:5.6mm;height:5.6mm;margin-top:.6mm;
border-radius:50%;border:1pt solid currentColor;flex:0 0 auto}
.st-row.ok .st-i{color:var(--jade-deep)}
.st-row.warn .st-i{color:var(--fox)}
.st-row.bad .st-i{color:var(--cinnabar)}
.st-row .st-i::before,.st-row .st-i::after{content:"";position:absolute;left:50%;top:50%;background:currentColor}
.st-row.ok .st-i::after{width:2.6mm;height:1.5mm;background:none;
border-left:1.3pt solid currentColor;border-bottom:1.3pt solid currentColor;
transform:translate(-50%,-72%) rotate(-45deg)}
.st-row.bad .st-i::before{width:2.4mm;height:1.2pt;transform:translate(-50%,-50%) rotate(45deg)}
.st-row.bad .st-i::after{width:2.4mm;height:1.2pt;transform:translate(-50%,-50%) rotate(-45deg)}
.st-row.warn .st-i::after{width:1.2pt;height:2.6mm;transform:translate(-50%,-60%)}
.st-row p{margin:0;font-size:9pt;line-height:1.88;color:var(--ink2)}
.st-row p b{font-family:var(--serif);font-size:9.8pt;color:var(--ink);margin-right:1.4mm}
/* 盘面影响总表：左栏盘面事实、右栏「判定词 + 影响」，判定词做成下划线小标 */
.imp-list{margin:2.4mm 0 5mm;border-top:1.4pt solid var(--ink);display:grid;gap:0}
.imp-row{display:grid;grid-template-columns:46mm minmax(0,1fr);gap:5mm;
padding:3.2mm 0 3.4mm;border:0;border-bottom:.5pt solid var(--line);
border-radius:0;background:transparent;box-shadow:none}
.imp-h{display:block}
.imp-h b{font-family:var(--serif);font-size:9.8pt;line-height:1.6;color:var(--ink)}
.imp-h span{display:block;margin-top:.6mm;font-size:7.4pt;line-height:1.65;
color:var(--faint);overflow-wrap:anywhere}
.imp-b{display:block;min-width:0}
.imp-tag{display:inline-block;margin:0 2mm 1.2mm 0;padding:0 0 .5mm;border:0;border-radius:0;
border-bottom:1pt solid var(--fox);background:transparent;color:var(--fox-deep);
font-family:var(--sans);font-size:6.8pt;font-weight:700;letter-spacing:.16em;white-space:nowrap}
.imp-tag.jade{background:transparent;border-bottom-color:var(--jade-deep);color:var(--jade-deep)}
.imp-tag.mute{background:transparent;border-bottom-color:var(--line2);color:var(--faint)}
.imp-tag.blue{background:transparent;border-bottom-color:#2F5F9E;color:#2F5F9E}
.imp-b p,.imp-b span{font-size:8.8pt;line-height:1.82;color:var(--ink2);overflow-wrap:anywhere}
.imp-b p{margin:0}
.imp-more{margin:0 0 4.6mm;border:0;border-top:.8pt solid var(--line2);border-radius:0;
background:transparent;padding:2.2mm 0}
.imp-more summary{cursor:pointer;font-size:8.2pt;color:var(--muted);font-weight:600;letter-spacing:.04em}
.imp-more .imp-list{margin-top:2.4mm;border-top:.8pt solid var(--line2)}
.imp-more .imp-row{background:transparent;box-shadow:none}
@media screen and (max-width:760px){
h2{margin:9mm 0 4.4mm;font-size:13.4pt}
h2::after{width:18mm;margin-top:2.6mm}
h3,h3.source-sub{gap:0 2.4mm;margin:5.4mm 0 2.4mm;font-size:11pt}
.source-sub .h3-plate{padding:1.4mm 3.8mm 1.4mm 2.2mm}
.source-sub .h3-t{font-size:10.8pt}
.source-sub .h3-plate.long{padding:1.2mm 2.6mm 1.3mm 2mm}
.source-sub .h3-plate.long .h3-t{font-size:9.8pt}
.source-sub .h3-s{flex:1 0 100%;margin-left:0;margin-top:1.4mm}
.source-sub .h3-s::before{display:none}
.kpi-row{grid-template-columns:1fr 1fr;border-bottom:.5pt solid var(--line2)}
.kpi{padding:2.8mm 3mm 3mm}
.kpi:nth-child(3){grid-column:1/-1;border-left:0;border-top:.5pt solid var(--line)}
.kpi .v{font-size:11.4pt}
.pe-grid{grid-template-columns:1fr 1fr}
.pe-item{padding:2.6mm 2.6mm 2.8mm}
.pe-item:nth-child(odd){border-left:0}
.pe-item:nth-child(n+3){border-top:.5pt solid var(--line)}
.pe-item b,.pe-item:first-child b{font-size:9pt;line-height:1.66}
.final-verdict{padding:6.4mm 5mm 5mm}
.final-verdict .fv-main{font-size:11.6pt;padding-left:4.6mm}
.final-verdict .fv-part{grid-template-columns:1fr;gap:1.4mm;padding:3.4mm 0}
.final-verdict .fv-part .fv-h{grid-column:1;padding-top:1mm}
.final-verdict .fv-part .fv-t,
.final-verdict .fv-part .fv-ul{grid-column:1}
.source-p.point{padding-left:0;padding-top:5mm}
.source-p.point::before{display:none}
.source-p.point .p-label{position:static;display:inline-block;width:auto;margin-bottom:1.2mm;
padding:.3mm 1.6mm;background:var(--paper-deep);border-radius:1mm}
.gl-q{font-size:10pt;padding-left:3.4mm}
.gl-a{padding-left:3.4mm}
.st-row{grid-template-columns:6mm minmax(0,1fr);gap:2.6mm}
.imp-row{grid-template-columns:1fr;gap:1.6mm;padding:2.6mm 0}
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
/* ===== 视觉升级层：盘眼 / 封面 / 章节题牌 / 四柱与全量表 / 影响图 / 判定卡 / 流年卡 / 导语与结论 ===== */
body{--wx-mu-c:#2F7A45;--wx-mu-s:#EAF4EC;--wx-mu-b:#B7DAC2;
--wx-huo-c:#C0392B;--wx-huo-s:#FBEAE7;--wx-huo-b:#EBC0B8;
--wx-tu-c:#A66428;--wx-tu-s:#F9EFE2;--wx-tu-b:#E3CBAE;
--wx-jin-c:#9A7416;--wx-jin-s:#FBF3DB;--wx-jin-b:#E4D3A2;
--wx-shui-c:#2F5F9E;--wx-shui-s:#EAF1FB;--wx-shui-b:#C2D4EC;}
.wx-mu{--wxc:var(--wx-mu-c);--wxs:var(--wx-mu-s);--wxb:var(--wx-mu-b);}
.wx-huo{--wxc:var(--wx-huo-c);--wxs:var(--wx-huo-s);--wxb:var(--wx-huo-b);}
.wx-tu{--wxc:var(--wx-tu-c);--wxs:var(--wx-tu-s);--wxb:var(--wx-tu-b);}
.wx-jin{--wxc:var(--wx-jin-c);--wxs:var(--wx-jin-s);--wxb:var(--wx-jin-b);}
.wx-shui{--wxc:var(--wx-shui-c);--wxs:var(--wx-shui-s);--wxb:var(--wx-shui-b);}

/* —— 封面一句话结论：从「竖条硬色」改成暖纸色题签卡 —— */
.cover-verdict{position:relative;display:flex;flex-direction:column;align-items:flex-start;gap:2mm;
margin:7mm 0 0;padding:4mm 4.8mm 4.2mm;background:linear-gradient(135deg,#FFFBF4 0%,var(--paper-deep) 55%,var(--fox-soft) 100%);
border:1pt solid var(--line2);border-left:3mm solid var(--fox-deep);border-radius:0!important;
box-shadow:1.6mm 1.6mm 0 var(--drop);overflow:hidden}
.cover-verdict::after{display:none}
.cover-verdict .cv-l{display:inline-flex;align-items:center;gap:1.6mm;writing-mode:horizontal-tb;text-orientation:mixed;
width:auto;padding:.6mm 2.8mm;border-radius:0!important;background:var(--fox-deep);color:#fff;
font-family:var(--sans);font-size:6.8pt;font-weight:700;letter-spacing:.14em;line-height:1.55}
.cover-verdict .cv-l::before{content:"";width:1.6mm;height:1.6mm;border-radius:0!important;background:#fff;opacity:.85}
.cover-verdict .cv-v{position:relative;z-index:1;margin:0;padding:0;font-family:var(--serif);
font-size:13.4pt;font-weight:600;line-height:1.9;color:var(--ink);letter-spacing:.01em;text-wrap:pretty}

/* —— 封面 KPI 三卡 —— */
.kpis{margin-top:4.6mm}
.kpis .kpi-row{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:2.4mm;border:0}
.kpis .kpi{padding:2.8mm 3.2mm 3mm;background:linear-gradient(160deg,#fff 0%,var(--kps,var(--paper-deep)) 100%);
border:1pt solid var(--kpb,var(--line2));border-radius:0!important;box-shadow:1mm 1mm 0 var(--drop)}
.kpis .kpi+.kpi{border-left:1pt solid var(--kpb,var(--line2))}
.kpis .kpi:nth-child(1){--kpc:var(--fox-deep);--kps:var(--fox-soft);--kpb:var(--fox)}
.kpis .kpi:nth-child(2){--kpc:var(--jade-deep);--kps:var(--jade-soft);--kpb:#B9DDD1}
.kpis .kpi:nth-child(3){--kpc:#8A6A1F;--kps:#F8F1DF;--kpb:#E0CE9F}
.kpis .kpi .l{display:flex;align-items:center;gap:1.6mm;margin:0;color:var(--kpc);
font-size:6.8pt;font-weight:700;letter-spacing:.16em}
.kpis .kpi .l::before{content:"";flex:0 0 auto;width:2.2mm;height:2.2mm;border-radius:0!important;background:var(--kpc)}
.kpis .kpi .v{margin-top:1.4mm;font-family:var(--serif);font-size:11.8pt;font-weight:700;line-height:1.4;color:var(--ink)}
.kpis .kpi .s{margin-top:.8mm;font-size:6.8pt;color:var(--muted);line-height:1.5}

/* —— 盘眼：五格图谱卡 —— */
.pan-essence{margin:0 0 5.4mm;padding:3.2mm 3.4mm 3.4mm;border:1pt solid var(--line2);
border-top:2.2pt solid var(--fox-deep);border-radius:0!important;
background:linear-gradient(135deg,var(--fox-soft) 0%,#fff 46%,var(--paper-deep) 100%);
box-shadow:1.4mm 1.4mm 0 var(--drop);counter-reset:pei}
.pe-title{display:flex;align-items:center;gap:2.4mm;margin:0 0 2.6mm;font-family:var(--serif);
font-size:10.8pt;font-weight:700;color:var(--fox-deep);letter-spacing:.14em}
.pe-title::before{content:"";flex:0 0 auto;width:3mm;height:3mm;background:var(--fox);
transform:rotate(45deg);border-radius:0!important}
.pe-title small{margin-left:auto;font-family:var(--sans);font-size:7.2pt;font-weight:500;color:var(--muted);letter-spacing:.03em}
.pe-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(28mm,1fr));gap:2mm;border:0}
.pe-item{--pec:var(--fox-deep);--pes:var(--fox-soft);position:relative;min-width:0;
padding:2.6mm 2.8mm 2.8mm;border:1pt solid var(--line);border-top:0;border-radius:0!important;
background:rgba(255,255,255,.92);box-shadow:0 .7mm 1.6mm rgba(31,42,55,.06);counter-increment:pei}
.pe-item::before{content:"";position:absolute;left:0;top:0;right:0;height:1.8pt;border-radius:0!important;background:var(--pec)}
.pe-item::after{content:counter(pei,decimal-leading-zero);position:absolute;right:2mm;top:1.8mm;
font-family:var(--num);font-size:6.4pt;font-weight:700;color:var(--pec);opacity:.38}
.pe-item:nth-child(1){--pec:var(--fox-deep);--pes:var(--fox-soft)}
.pe-item:nth-child(2){--pec:var(--jade-deep);--pes:var(--jade-soft)}
.pe-item:nth-child(3){--pec:#2F5F9E;--pes:#EAF1FB}
.pe-item:nth-child(4){--pec:#8A6A1F;--pes:#F7F1E2}
.pe-item:nth-child(5){--pec:#6B4A8E;--pes:#F1ECF7}
.pe-item span{display:inline-flex;align-items:center;gap:1mm;margin-bottom:1.2mm;padding:.3mm 1.8mm;
border-radius:0!important;background:var(--pes);color:var(--pec);font-size:6.6pt;font-weight:700;
letter-spacing:.1em;line-height:1.55}
.pe-item b{display:block;font-family:var(--serif);font-size:8.6pt;font-weight:700;line-height:1.65;
color:var(--ink);overflow-wrap:anywhere}
.pe-item:first-child{background:linear-gradient(160deg,#fff 0%,var(--fox-soft) 100%);border-color:var(--fox);
box-shadow:1mm 1mm 0 rgba(232,131,58,.18)}
.pe-item:first-child::after{opacity:.55}
.pe-item:first-child b{font-size:10.6pt;line-height:1.55;color:var(--fox-deep)}

/* —— 章内小节题牌：去掉墨黑硬块，改成暖色题签 —— */
.source-sub .h3-plate,.source-sub .h3-plate.long{display:inline-flex;align-items:center;gap:2.4mm;
padding:1.4mm 4mm 1.4mm 1.8mm;background:linear-gradient(90deg,var(--fox-soft) 0%,#fff 95%);
color:var(--ink);border-left:2.6pt solid var(--fox-deep);border-radius:0!important;
clip-path:none;box-shadow:1mm 1mm 0 rgba(211,201,182,.35)}
.source-sub .h3-n,.source-sub .h3-plate.long .h3-n{display:inline-flex;align-items:center;justify-content:center;
min-width:8.6mm;padding:.5mm 1.8mm;border:0;border-radius:0!important;background:var(--fox-deep);color:#fff;
font-family:var(--num);font-size:6.9pt;font-weight:700;letter-spacing:.04em;line-height:1.5;opacity:1}
.source-sub .h3-t,.source-sub .h3-plate.long .h3-t{font-family:var(--serif);font-size:11.4pt;font-weight:700;
color:var(--ink);letter-spacing:.03em;line-height:1.55}

/* —— 盘面卡通用外观 —— */
figure.pan-card{margin:2.4mm 0 5mm;border:1pt solid var(--line2);border-radius:0!important;
box-shadow:1.6mm 1.6mm 0 var(--drop);overflow:hidden;background:var(--card)}
figure.pan-card .pan-cap{padding:2.6mm 3.6mm;border-bottom:1pt solid var(--line2);
background:linear-gradient(90deg,var(--fox-soft),#fff 90%);font-family:var(--serif);
font-size:10pt;font-weight:700;color:var(--fox-deep);letter-spacing:.08em}
figure.pan-card .pan-foot{display:flex;flex-wrap:wrap;align-items:center;gap:1.4mm 2mm;
padding:2.8mm 3.4mm;border-top:1pt solid var(--line2);background:linear-gradient(180deg,var(--paper-deep),#fff)}
figure.pan-card .pan-foot span{font-size:7.6pt;color:var(--ink2);background:#fff;
border:1pt solid var(--line);border-radius:0!important;padding:.7mm 2.4mm;line-height:1.6}
figure.pan-card .pan-foot span.plain{flex:1 0 100%;border:0;background:transparent;padding:0;
font-size:7.4pt;color:var(--muted);line-height:1.7}

/* —— 八字四柱盘：四柱分色卡 + 五行字色 + 结构化盘脚 —— */
.pn-sizhu .sz-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2mm;padding:3mm;background:var(--paper)}
.pn-sizhu .sz-pillar{--pc:var(--fox-deep);--ps:var(--fox-soft);--pb:var(--fox);
display:flex;flex-direction:column;align-items:center;padding:2.8mm 2.2mm 3mm;
border:1pt solid var(--line);border-top:2.6pt solid var(--pc);border-radius:0!important;
background:linear-gradient(180deg,#fff 0%,var(--ps) 100%);box-shadow:1mm 1mm 0 var(--drop)}
.pn-sizhu .sz-pillar:nth-child(1){--pc:#2F7F6B;--ps:#EEF7F2;--pb:#B9DDD1}
.pn-sizhu .sz-pillar:nth-child(2){--pc:#2F5F9E;--ps:#EAF1FB;--pb:#C2D4EC}
.pn-sizhu .sz-pillar:nth-child(3),.pn-sizhu .sz-pillar.day{--pc:var(--fox-deep);--ps:var(--fox-soft);--pb:var(--fox)}
.pn-sizhu .sz-pillar:nth-child(4){--pc:#8A6A1F;--ps:#F7F1E2;--pb:#E0CE9F}
.pn-sizhu .sz-pillar.day{background:linear-gradient(180deg,#fff 0%,var(--fox-soft) 100%);border-color:var(--fox);
box-shadow:1.4mm 1.4mm 0 rgba(232,131,58,.18)}
.pn-sizhu .sz-k{display:inline-flex;align-items:center;justify-content:center;padding:.35mm 2.4mm;
border:.8pt solid var(--pb);border-radius:0!important;background:rgba(255,255,255,.8);color:var(--pc);
font-size:6.8pt;font-weight:700;letter-spacing:.12em;line-height:1.55}
.pn-sizhu .sz-ss{margin-top:1.4mm;font-size:8pt;color:var(--pc);font-weight:700;letter-spacing:.04em;line-height:1.5}
.pn-sizhu .sz-gz{display:flex;flex-direction:column;align-items:center;gap:1.2mm;margin:1.6mm 0 2.2mm;
font-family:var(--serif);line-height:1;text-align:center;letter-spacing:0}
.pn-sizhu .sz-gz .gz-c{display:inline-flex;align-items:center;justify-content:center;
width:10.8mm;height:10.8mm;border:1pt solid var(--wxb,var(--line2));border-radius:0!important;
background:var(--wxs,var(--paper-deep));color:var(--wxc,var(--ink));
font-family:var(--serif);font-size:20pt;font-weight:700;line-height:1;
box-shadow:inset 0 0 0 .35mm rgba(255,255,255,.78),0 .8mm 1.4mm rgba(31,42,55,.06)}
.pn-sizhu .sz-line{display:flex;gap:1.6mm;align-items:baseline;width:100%;padding:.9mm 0;
border-top:1pt dotted var(--line2)}
.pn-sizhu .sz-line i{flex:0 0 8.4mm;font-style:normal;font-size:6.6pt;font-weight:600;
color:var(--muted);letter-spacing:.06em;line-height:1.7}
.pn-sizhu .sz-line span{flex:1 1 auto;font-size:8.2pt;color:var(--ink2);text-align:right;
line-height:1.7;font-weight:500;overflow-wrap:anywhere}
.pn-sizhu .sz-line .sz-cang{display:inline-block;margin-left:.4mm;font-weight:700;color:var(--wxc,var(--ink2))}
.pn-sizhu .sz-cang:first-child{margin-left:0}
figure.pan-card.pn-sizhu .pan-foot{display:grid;grid-template-columns:1fr;gap:1.2mm;padding:2.8mm 3mm 3mm;
border-top:1pt solid var(--line2);background:linear-gradient(180deg,var(--paper-deep),#fff)}
figure.pan-card.pn-sizhu .pan-foot span{display:grid;grid-template-columns:11.6mm minmax(0,1fr);gap:2.2mm;
align-items:baseline;width:auto;padding:1.4mm 2mm;border:1pt solid var(--line);border-radius:0!important;
background:rgba(255,255,255,.86);font-size:7.8pt;line-height:1.7;color:var(--ink2)}
figure.pan-card.pn-sizhu .pan-foot span i{display:inline-block;padding:.3mm 1.2mm;border-radius:0!important;
background:var(--fox-soft);color:var(--fox-deep);font-style:normal;font-size:6.6pt;font-weight:700;
letter-spacing:.08em;text-align:center;white-space:nowrap;line-height:1.6}
figure.pan-card.pn-sizhu .pan-foot span b{font-weight:500;color:var(--ink2);overflow-wrap:anywhere}

/* —— 导语 / 判定卡：同一种标签胶囊、同一种正文节奏 —— */
.source-p{font-size:9.4pt;line-height:1.94;color:var(--ink2)}
.source-p.point{--lpc:var(--fox-deep);--lps:var(--fox-soft);position:relative;margin:0 0 3.2mm;
padding:2.8mm 3.4mm 2.8mm 3.8mm;border:1pt solid var(--line);border-left:2.2pt solid var(--lpc);
border-radius:0!important;background:linear-gradient(110deg,#fff 0%,var(--paper-deep) 100%);
box-shadow:1mm 1mm 0 var(--drop);font-size:9.4pt;line-height:1.94;color:var(--ink2)}
.source-p.point::before{display:none}
.source-p.point .p-label,.source-p.point[data-k] .p-label{position:static;display:inline-flex;
align-items:center;gap:1mm;width:auto;margin:0 2mm 1.2mm 0;padding:.45mm 2.2mm;border:0;
border-radius:0!important;background:var(--lps);color:var(--lpc);font-family:var(--sans);font-size:6.8pt;
font-weight:700;letter-spacing:.08em;line-height:1.55;text-align:left;vertical-align:.2mm}
.source-p.point .p-label::before{content:"";width:1.4mm;height:1.4mm;border-radius:0!important;background:var(--lpc)}
.source-p.point[data-k*="术语"]{--lpc:var(--fox-deep);--lps:var(--fox-soft)}
.source-p.point[data-k*="白话"]{--lpc:var(--jade-deep);--lps:var(--jade-soft)}
.source-p.point[data-k*="套到"]{--lpc:#2F5F9E;--lps:#EAF1FB}
.source-p.point[data-k*="什么时候算我错"],.source-p.point[data-k*="反例"],
.source-p.point[data-k*="提醒"]{--lpc:var(--cinnabar);--lps:#FDF1EE}
.source-p.point[data-k*="转折"],.source-p.point[data-k*="但"]{--lpc:#A66428;--lps:#F8F0E4}
.source-p.point[data-k*="依据"],.source-p.point[data-k*="怎么读"],
.source-p.point[data-k*="原文"]{--lpc:var(--ink2);--lps:var(--paper-deep)}
.lead-p{margin:0 0 3.2mm;padding:2.8mm 3.4mm 2.8mm 3.8mm;border:1pt solid var(--line);
border-left:2.2pt solid var(--jade-deep);border-radius:0!important;
background:linear-gradient(110deg,#fff 0%,var(--paper-deep) 100%);box-shadow:1mm 1mm 0 var(--drop)}
.lead-p b{display:inline-flex;align-items:center;gap:1mm;margin:0 2mm 1.2mm 0;padding:.45mm 2.2mm;
border-radius:0!important;background:var(--jade-soft);color:var(--jade-deep);font-family:var(--sans);
font-size:6.8pt;font-weight:700;letter-spacing:.08em;line-height:1.55}
.lead-p b::before{content:"";width:1.4mm;height:1.4mm;border-radius:0!important;background:var(--jade-deep);
margin:0;vertical-align:0}
.lead-p span{display:inline;font-size:9.4pt;line-height:1.94;color:var(--ink2)}
.verdict-card{margin:2.4mm 0 4.2mm;border:1pt solid var(--line2);border-left:2.6pt solid var(--fox-deep);
border-radius:0!important;background:var(--card);box-shadow:1.2mm 1.2mm 0 var(--drop);overflow:hidden}
.vc-head,.vc-head[data-k*="术语"]{padding:3mm 3.6mm 2.8mm;
background:linear-gradient(120deg,var(--fox-soft) 0%,#fff 88%);border-bottom:1pt solid var(--line)}
.vc-head>span{display:inline-flex;align-items:center;gap:1.2mm;margin-bottom:1.6mm;padding:.5mm 2.4mm;
border-radius:0!important;background:var(--fox-deep);color:#fff;font-family:var(--sans);font-size:6.9pt;
font-weight:700;letter-spacing:.1em;line-height:1.5}
.vc-head>span::before{content:"";width:1.4mm;height:1.4mm;border-radius:0!important;background:#fff;opacity:.85}
.vc-head .vc-conclusion,.vc-head[data-k*="术语"] .vc-conclusion{font-family:var(--serif);font-size:10.2pt;
font-weight:600;line-height:1.9;color:var(--ink)}
.vc-body{padding:2.6mm 3.6mm 1mm;background:#fff}
.vc-body .source-p.point{margin:0;padding:2.8mm 0 0;border:0;border-radius:0!important;background:transparent;box-shadow:none}
.vc-body .source-p.point:first-child{padding-top:0}
.vc-body .source-p.point+.source-p.point{margin-top:2.8mm;border-top:1pt dotted var(--line2)}

/* —— 术语 / 键值阵：带序号的彩签卡 —— */
.tb-kv{display:grid;grid-template-columns:repeat(auto-fit,minmax(52mm,1fr));gap:2.2mm;counter-reset:kvi}
.tb-kv:has(> .tb-kv-item:nth-child(4):last-child){grid-template-columns:repeat(2,minmax(0,1fr))}
.tb-kv-item{--kvc:var(--fox-deep);--kvs:var(--fox-soft);--kvb:var(--fox);position:relative;
display:flex;flex-direction:column;gap:.9mm;padding:2.6mm 3mm 2.8mm;border:1pt solid var(--line);
border-top:2pt solid var(--kvc);border-radius:0!important;background:linear-gradient(160deg,#fff 0%,var(--paper-deep) 100%);
box-shadow:.8mm .8mm 0 var(--drop);counter-increment:kvi;overflow:hidden}
.tb-kv-item:nth-child(4n+1){--kvc:var(--fox-deep);--kvs:var(--fox-soft);--kvb:var(--fox)}
.tb-kv-item:nth-child(4n+2){--kvc:var(--jade-deep);--kvs:var(--jade-soft);--kvb:#B9DDD1}
.tb-kv-item:nth-child(4n+3){--kvc:#2F5F9E;--kvs:#EAF1FB;--kvb:#C2D4EC}
.tb-kv-item:nth-child(4n+4){--kvc:#8A6A1F;--kvs:#F7F1E2;--kvb:#E0CE9F}
.tb-kv-item::after{content:counter(kvi,decimal-leading-zero);position:absolute;right:2.4mm;top:2mm;
font-family:var(--num);font-size:7.2pt;font-weight:700;color:var(--kvc);opacity:.28}
.tb-kv-item i{align-self:flex-start;font-style:normal;padding:.35mm 2mm;border-radius:0!important;
background:var(--kvs);color:var(--kvc);font-family:var(--sans);font-size:6.8pt;font-weight:700;
letter-spacing:.1em;line-height:1.55}
.tb-kv-item b{padding-right:4mm;font-family:var(--serif);font-size:9.8pt;font-weight:600;
color:var(--ink);line-height:1.68}
.tb-kv-note{display:block;margin-top:1mm;padding-top:1.2mm;border-top:1pt dotted var(--line2);
font-size:7.8pt;color:var(--ink2);line-height:1.75}

/* —— 判定卡：色带卡头 + 判定徽章 —— */
.tb-vds{display:flex;flex-direction:column;gap:2mm}
.tb-vd{--vdc:var(--fox-deep);--vds:var(--fox-soft);display:flex;flex-direction:column;gap:0;
padding:0;background:#fff;border:1pt solid var(--line);border-left:2.6pt solid var(--vdc);
border-radius:0!important;box-shadow:1mm 1mm 0 var(--drop);overflow:hidden}
.tb-vd.ji{--vdc:var(--jade-deep);--vds:var(--jade-soft);box-shadow:1mm 1mm 0 var(--drop)}
.tb-vd.xiong{--vdc:var(--cinnabar);--vds:#FDF1EE}
.tb-vd.zhong{--vdc:var(--fox-deep);--vds:var(--fox-soft)}
.tb-vd-h{display:flex;align-items:center;justify-content:space-between;gap:2.4mm;flex-wrap:wrap;
padding:2.4mm 3mm;border-bottom:1pt solid var(--line);background:linear-gradient(90deg,var(--vds),#fff 85%)}
.tb-vd-h b{font-family:var(--serif);font-size:10.8pt;font-weight:700;color:var(--ink);line-height:1.5}
.tb-vd-badge{flex:0 1 auto;max-width:100%;padding:.5mm 2.2mm;border:0;border-radius:0!important;
background:#fff;color:var(--vdc);font-family:var(--sans);font-size:7pt;font-weight:700;
line-height:1.55;box-shadow:inset 0 0 0 .8pt var(--vdc);overflow-wrap:anywhere}
.tb-vd-badge b{font:inherit;font-weight:800;color:inherit;margin:0}
.tb-vd-badge{white-space:normal!important;word-break:break-word;text-align:left}
.tb-vd .tb-rc-body{display:grid;grid-template-columns:repeat(auto-fit,minmax(40mm,1fr));
gap:1.4mm 4mm;padding:2.2mm 3mm 2.6mm}
.tb-vd .tb-rc-body span{font-size:8.6pt;color:var(--ink2);line-height:1.78}
.tb-vd .tb-rc-body i{display:block;margin-bottom:.3mm;font-style:normal;font-size:6.4pt;
font-weight:700;letter-spacing:.1em;color:var(--vdc)}

/* —— 记录卡：去掉密表小方盒，改成「竖排题头 + 双栏细线档案卡」 —— */
.tb-rcs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2.6mm;align-items:stretch;counter-reset:rci}
.tb-rc{--rcc:var(--fox-deep);--rcs:var(--fox-soft);--rcb:var(--fox);position:relative;counter-increment:rci;
display:flex;flex-direction:column;gap:0;padding:0;background:linear-gradient(170deg,#fff 0%,#fff 62%,var(--rcs) 145%);
border:1pt solid var(--line);border-top:2.2pt solid var(--rcc);border-radius:0!important;
box-shadow:1mm 1mm 0 var(--drop);overflow:hidden}
.tb-rc:nth-child(4n+1){--rcc:var(--fox-deep);--rcs:var(--fox-soft);--rcb:var(--fox)}
.tb-rc:nth-child(4n+2){--rcc:var(--jade-deep);--rcs:var(--jade-soft);--rcb:#B9DDD1}
.tb-rc:nth-child(4n+3){--rcc:#2F5F9E;--rcs:#EAF1FB;--rcb:#C2D4EC}
.tb-rc:nth-child(4n+4){--rcc:#8A6A1F;--rcs:#F7F1E2;--rcb:#E0CE9F}
.tb-rc-k{position:relative;display:flex;align-items:center;gap:2mm;margin:0;padding:2.8mm 3.4mm 2.4mm;
border-bottom:1pt solid var(--line);background:linear-gradient(100deg,var(--rcs),#fff 82%);
font-family:var(--serif);font-size:11.8pt;font-weight:700;color:var(--ink);letter-spacing:.06em;line-height:1.45}
.tb-rc-k::before{content:"";flex:0 0 auto;width:2.4mm;height:2.4mm;border-radius:0!important;background:var(--rcc);
box-shadow:0 0 0 1.1mm rgba(255,255,255,.78)}
.tb-rc-k::after{content:counter(rci,decimal-leading-zero);margin-left:auto;font-family:var(--num);
font-size:7pt;font-weight:700;color:var(--rcc);opacity:.42;letter-spacing:.04em}
.tb-rc .tb-rc-body{display:grid;grid-template-columns:1fr 1fr;gap:0 5mm;padding:1.4mm 3.4mm 2.6mm;align-items:start}
.tb-rc .tb-rc-body span{display:flex;flex-direction:column;gap:.45mm;min-width:0;padding:1.8mm 0 1.7mm;
border:0;border-bottom:1pt dotted var(--line2);border-radius:0!important;background:transparent;
font-size:8.8pt;font-weight:500;color:var(--ink);line-height:1.65;overflow-wrap:anywhere}
.tb-rc .tb-rc-body i{display:block;margin:0;font-style:normal;font-size:6.4pt;font-weight:700;
letter-spacing:.1em;color:var(--rcc);opacity:.88;line-height:1.45}

/* —— 八字四柱全量表：四柱分色档案卡，干支大字 + 五行色 + 细线字段 —— */
.tb-rcs.tb-pillars{grid-template-columns:repeat(4,minmax(0,1fr));gap:2.2mm;counter-reset:none}
.rcp{--pc:#2F7F6B;--ps:#EEF7F2;--pb:#B9DDD1;position:relative;display:flex;flex-direction:column;
min-width:0;background:linear-gradient(180deg,#fff 0%,var(--ps) 130%);border:1pt solid var(--pb);
border-radius:0!important;box-shadow:1.2mm 1.2mm 0 var(--drop);overflow:hidden}
.rcp::before{content:"";position:absolute;left:0;top:0;right:0;height:2.8pt;
background:linear-gradient(90deg,var(--pc),var(--pb))}
.rcp:nth-child(1){--pc:#2F7F6B;--ps:#EEF7F2;--pb:#B9DDD1}
.rcp:nth-child(2){--pc:#2F5F9E;--ps:#EAF1FB;--pb:#C2D4EC}
.rcp:nth-child(3){--pc:var(--fox-deep);--ps:var(--fox-soft);--pb:var(--fox);
box-shadow:1.4mm 1.4mm 0 rgba(232,131,58,.18)}
.rcp:nth-child(4){--pc:#8A6A1F;--ps:#F7F1E2;--pb:#E0CE9F}
.rcp-top{display:flex;align-items:center;gap:1.3mm;padding:3mm 2.6mm 2mm}
.rcp-no{font-family:var(--num);font-size:6.4pt;font-weight:700;color:var(--pc);opacity:.65;line-height:1}
.rcp-name{font-family:var(--serif);font-size:11.6pt;font-weight:700;color:var(--ink);
letter-spacing:.06em;line-height:1.4}
.rcp:nth-child(3) .rcp-name{color:var(--fox-deep)}
.rcp-ss{margin-left:auto;padding:.3mm 1.8mm;border-radius:0!important;background:rgba(255,255,255,.86);
border:.8pt solid var(--pb);color:var(--pc);font-size:6.7pt;font-weight:700;line-height:1.55;white-space:nowrap}
.rcp-hero{display:grid;grid-template-columns:1fr 1fr;gap:1.6mm;padding:0 2.6mm 2.6mm}
.rcp-char{display:flex;flex-direction:column;align-items:center;gap:.8mm;padding:1.8mm 1mm 2mm;
border:1pt solid var(--wxb,var(--line2));border-radius:0!important;
background:linear-gradient(180deg,#fff 0%,var(--wxs,var(--paper-deep)) 100%);
box-shadow:inset 0 0 0 .35mm rgba(255,255,255,.8),0 .7mm 1.4mm rgba(31,42,55,.05)}
.rcp-char i{font-style:normal;font-size:6.1pt;font-weight:700;letter-spacing:.12em;
color:var(--wxc,var(--muted));opacity:.72;line-height:1.2}
.rcp-char b{font-family:var(--serif);font-size:19.5pt;font-weight:700;line-height:1.08;
color:var(--wxc,var(--ink))}
.rcp-rows{display:flex;flex-direction:column;padding:0 2.8mm 2.2mm}
.rcp-row{display:grid;grid-template-columns:12.2mm minmax(0,1fr);gap:1.4mm;align-items:baseline;
padding:1.3mm 0;border-top:1pt dotted var(--line2)}
.rcp-row i{font-style:normal;font-size:6.4pt;font-weight:700;color:var(--muted);
letter-spacing:.04em;line-height:1.6;white-space:nowrap}
.rcp-row span{font-size:8pt;font-weight:500;color:var(--ink);line-height:1.65;
text-align:right;overflow-wrap:anywhere}
.rcp-row .sz-cang{display:inline-block;margin-left:.4mm;font-weight:700;color:var(--wxc,var(--ink))}
.rcp-row .sz-cang:first-child{margin-left:0}

/* —— 盘面影响总表：事实→判定→影响 的彩脊图卡 —— */
.imp-list{display:grid;gap:1.8mm;margin:2.4mm 0 4.4mm;border-top:0}
.imp-row{--impc:var(--line2);--imps:var(--paper-deep);display:grid;grid-template-columns:44mm minmax(0,1fr);
gap:3.2mm;align-items:start;padding:2.6mm 3.2mm;border:1pt solid var(--line);
border-left:2.6pt solid var(--impc);border-radius:0!important;
background:linear-gradient(100deg,#fff 0%,var(--paper-deep) 100%);box-shadow:.8mm .8mm 0 var(--drop)}
.imp-row:has(.imp-tag.foxt){--impc:var(--fox-deep);--imps:var(--fox-soft)}
.imp-row:has(.imp-tag.jade){--impc:var(--jade-deep);--imps:var(--jade-soft)}
.imp-row:has(.imp-tag.blue){--impc:#2F5F9E;--imps:#EAF1FB}
.imp-row:has(.imp-tag.mute){--impc:#9AA3AC;--imps:var(--paper-deep)}
.imp-h{display:block}
.imp-h b{display:flex;align-items:baseline;gap:1.6mm;font-family:var(--serif);font-size:9.8pt;
font-weight:700;line-height:1.6;color:var(--ink)}
.imp-h b::before{content:"";flex:0 0 auto;width:1.8mm;height:1.8mm;background:var(--impc);
transform:rotate(45deg);border-radius:0!important;align-self:center}
.imp-h span{display:block;margin-top:.6mm;font-size:7.4pt;line-height:1.65;color:var(--muted);overflow-wrap:anywhere}
.imp-b{display:grid;grid-template-columns:15mm minmax(0,1fr);gap:2.4mm;align-items:start;min-width:0}
.imp-b .imp-tag,.imp-tag{display:inline-flex;align-items:center;justify-content:center;margin:0;
padding:.8mm 1.6mm;border:0;border-radius:0!important;background:var(--impc);color:#fff;
font-family:var(--sans);font-size:6.8pt;font-weight:700;letter-spacing:.06em;line-height:1.5;
white-space:nowrap;box-shadow:0 .6mm 1.2mm rgba(0,0,0,.06);align-self:start}
.imp-tag.jade{background:var(--impc);color:#fff}
.imp-tag.blue{background:var(--impc);color:#fff}
.imp-tag.mute{background:var(--paper-deep);color:var(--muted);box-shadow:inset 0 0 0 .8pt var(--line2)}
.imp-b p,.imp-b>span:not(.imp-tag){font-size:8.8pt;line-height:1.82;color:var(--ink2);overflow-wrap:anywhere}
.imp-b p{margin:0}
.imp-more{margin:0 0 4.6mm;padding:2mm 3mm;border:1pt dashed var(--line2);border-radius:0!important;
background:var(--paper-deep)}
.imp-more summary{cursor:pointer;font-size:8.4pt;color:var(--fox-deep);font-weight:700;letter-spacing:.03em}
.imp-more .imp-list{margin-top:2.4mm}
.imp-more .imp-row{box-shadow:none;background:#fff}

/* —— 状态清单：三类信号同构彩卡，修掉 .warn 串样式 —— */
.st-list{display:grid;gap:1.6mm;margin:2.6mm 0 4.6mm;border-top:0}
.st-row,.st-list .st-row{--stc:var(--jade-deep);--stbg:#F4FAF6;--stl:var(--jade-soft);
display:grid;grid-template-columns:8mm minmax(0,1fr);gap:3mm;align-items:start;margin:0;
padding:3mm 3.4mm;border:1pt solid var(--line);border-left:2.4pt solid var(--stc);
border-radius:0!important;background:linear-gradient(100deg,#fff 0%,var(--stbg) 100%);
box-shadow:1mm 1mm 0 var(--drop);color:var(--ink2)}
.st-row.ok{--stc:var(--jade-deep);--stbg:#F4FAF6;--stl:var(--jade-soft)}
.st-row.warn,.st-list .st-row.warn{--stc:#B67A1E;--stbg:#FFF9EC;--stl:#FBF0D6;
border:1pt solid #E8D3A6;border-left:2.4pt solid var(--stc);background:linear-gradient(100deg,#fff 0%,var(--stbg) 100%);
color:var(--ink2)}
.st-row.bad{--stc:var(--cinnabar);--stbg:#FDF4F2;--stl:#F8DFDA}
.st-list .st-row.ok .st-i,.st-list .st-row.warn .st-i,.st-list .st-row.bad .st-i{position:relative;
display:block;width:6mm;height:6mm;margin-top:.2mm;border:0;border-radius:0!important;color:#fff;
flex:0 0 auto;box-shadow:0 0 0 1.2mm var(--stl)}
.st-list .st-row.ok .st-i{background:var(--jade-deep)}
.st-list .st-row.warn .st-i{background:#B67A1E}
.st-list .st-row.bad .st-i{background:var(--cinnabar)}
.st-row p{margin:0;font-size:9pt;line-height:1.9;color:var(--ink2)}
.st-row p b:first-child{display:block;width:fit-content;margin:0 0 1.2mm;padding:.4mm 2.2mm;
border-radius:0!important;background:var(--stl);color:var(--stc);font-family:var(--sans);
font-size:8.4pt;font-weight:700;letter-spacing:.04em;line-height:1.6}
.st-row p b:not(:first-child){font-family:var(--serif);font-size:9.6pt;color:var(--ink);margin:0}

/* —— 标签清单：定义卡 + 子项缩进卡 —— */
.def-list{display:grid;gap:1.4mm;margin:2.4mm 0 4.6mm;border-top:0}
.def-row{display:grid;grid-template-columns:auto minmax(0,1fr);gap:3mm;align-items:start;
padding:2.4mm 3mm 2.4mm 2.6mm;border:1pt solid var(--line);border-left:2.2pt solid var(--fox);
border-radius:0!important;background:linear-gradient(100deg,#fff 0%,var(--paper-deep) 100%)}
.def-k{display:inline-block;min-width:16mm;margin-top:.2mm;padding:.7mm 2.2mm;
border-radius:0!important;background:var(--fox-soft);color:var(--fox-deep);font-size:7.4pt;font-weight:700;
letter-spacing:.04em;line-height:1.6;white-space:nowrap;text-align:center}
.def-v{padding-top:.2mm;font-size:9.2pt;line-height:1.9;color:var(--ink2);overflow-wrap:anywhere}
.def-list.bound{border-top:0}
.def-list.bound .def-row{border-left-color:var(--cinnabar);background:linear-gradient(100deg,#fff 0%,#FDF6F4 100%)}
.def-list.bound .def-k{background:#FDF1EE;color:var(--cinnabar)}
.def-row:has(.def-k.dot){grid-template-columns:6mm minmax(0,1fr);gap:1.8mm;margin-left:7mm;
padding:2mm 2.8mm;border-left:1.8pt solid var(--line2);background:#fff}
.def-k.dot{min-width:0;padding:0;background:transparent;color:var(--faint);font-size:10pt;text-align:center}

/* —— 字段卡 / 流年卡：四色卡系 + 序号水印 + 同色系字段签 —— */
.fc-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(58mm,1fr));gap:2.6mm;margin:2.4mm 0 4.6mm;counter-reset:fci}
.fc{--fcc:var(--fox-deep);--fcs:var(--fox-soft);--fcb:var(--fox);position:relative;counter-increment:fci;
display:flex;flex-direction:column;padding:0;border:1pt solid var(--line);border-top:2pt solid var(--fcc);
border-radius:0!important;background:linear-gradient(170deg,#fff 0%,#fff 58%,var(--fcs) 160%);
box-shadow:1mm 1mm 0 var(--drop);overflow:hidden}
.fc:nth-child(4n+1){--fcc:var(--fox-deep);--fcs:var(--fox-soft);--fcb:var(--fox)}
.fc:nth-child(4n+2){--fcc:var(--jade-deep);--fcs:var(--jade-soft);--fcb:#B9DDD1}
.fc:nth-child(4n+3){--fcc:#2F5F9E;--fcs:#EAF1FB;--fcb:#C2D4EC}
.fc:nth-child(4n+4){--fcc:#8A6A1F;--fcs:#F7F1E2;--fcb:#E0CE9F}
.fc header{display:flex;align-items:center;gap:2mm;margin:0;padding:2.8mm 3.2mm 2.4mm;
border-bottom:1pt solid var(--line);background:linear-gradient(105deg,var(--fcs),#fff 86%)}
.fc header::before{content:"";flex:0 0 auto;width:2.4mm;height:2.4mm;border-radius:0!important;background:var(--fcc);
box-shadow:0 0 0 1mm rgba(255,255,255,.78)}
.fc header b{font-family:var(--serif);font-size:10.8pt;font-weight:700;line-height:1.5;color:var(--ink);letter-spacing:.02em}
.fc header::after{content:counter(fci,decimal-leading-zero);margin-left:auto;flex:0 0 auto;
font-family:var(--num);font-size:7pt;font-weight:700;color:var(--fcc);opacity:.42;letter-spacing:.04em}
.fc-body{display:grid;gap:0;flex:1 1 auto;padding:1.4mm 3.2mm 2.2mm}
.fc-f{display:grid;grid-template-columns:auto minmax(0,1fr);column-gap:2.4mm;align-items:baseline;
margin:0;padding:1.5mm 0;border-bottom:1pt dashed var(--line)}
.fc-f:last-child{border-bottom:0}
.fc-f i{display:inline-flex;align-items:center;justify-content:center;flex:none;min-width:15mm;
padding:.35mm 1.6mm;white-space:nowrap;border-radius:0!important;background:var(--fcs);color:var(--fcc);
font-style:normal;font-size:6.6pt;font-weight:700;letter-spacing:.06em;text-align:center;line-height:1.6}
.fc-f span{font-size:8.7pt;line-height:1.8;color:var(--ink2);overflow-wrap:anywhere}
.fc-f span b{font-size:9.4pt;color:var(--fcc)}

/* —— 两法对照 / 评分算法卡：公式条 + 大分数 + 结论签 —— */
.fc-grid.fc-metric{grid-template-columns:repeat(auto-fit,minmax(76mm,1fr));gap:2.8mm;counter-reset:fci}
.fc-metric .fc{counter-increment:fci;border:1pt solid var(--line2);border-top:0;border-radius:0!important;
background:linear-gradient(155deg,#fff 0%,#fff 48%,var(--fcs) 150%);
box-shadow:1.4mm 1.4mm 0 var(--drop)}
.fc-metric .fc::before{content:"";position:absolute;left:0;right:0;top:0;height:2.6pt;
background:linear-gradient(90deg,var(--fcc),var(--fcb));z-index:1}
.fc-metric .fc header{padding:3.4mm 3.8mm 2.8mm;border-bottom:1pt dashed var(--line2);
background:linear-gradient(120deg,var(--fcs) 0%,#fff 80%)}
.fc-metric .fc header::before{width:2.6mm;height:2.6mm;box-shadow:0 0 0 1.1mm rgba(255,255,255,.85)}
.fc-metric .fc header b{font-size:11.6pt;letter-spacing:.03em}
.fc-metric .fc header::after{font-size:10pt;opacity:.32}
.fc-metric .fc-body{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);
grid-template-areas:"algo algo" "score result";gap:2mm 2.4mm;padding:2.8mm 3.8mm 3.4mm;align-items:stretch}
.fc-metric .fc-f{display:flex;flex-direction:column;align-items:stretch;gap:.8mm;margin:0;padding:0;border:0}
.fc-metric .fc-f i{display:inline-flex;align-items:center;justify-content:flex-start;gap:1.2mm;
min-width:0;padding:0;border-radius:0!important;background:transparent;color:var(--fcc);
font-size:6.6pt;font-weight:700;letter-spacing:.14em;line-height:1.5}
.fc-metric .fc-f-algo{grid-area:algo;padding:2.2mm 2.6mm;border:1pt solid var(--line);border-radius:0!important;
background:rgba(255,255,255,.78)}
.fc-metric .fc-f-algo i::before{content:"";width:1.5mm;height:1.5mm;background:var(--fcc);transform:rotate(45deg);border-radius:0!important}
.fc-metric .fc-f-algo span{font-size:8.6pt;font-weight:500;color:var(--ink);line-height:1.8;
letter-spacing:.01em;font-variant-numeric:tabular-nums}
.fc-metric .fc-f-score{grid-area:score;justify-content:center;padding:2.2mm 2.6mm 2.4mm;
border:1pt solid var(--fcb);border-radius:0!important;background:linear-gradient(145deg,var(--fcs) 0%,#fff 120%)}
.fc-metric .fc-f-score span{font-family:var(--serif);font-size:22pt;font-weight:700;line-height:1.15;
color:var(--fcc);letter-spacing:-.01em}
.fc-metric .fc-f-score span b{font-size:inherit;color:inherit}
.fc-metric .fc-f-result{grid-area:result;justify-content:center;padding:2.2mm 2.8mm 2.2mm;
border:1pt solid var(--line);border-left:2.2pt solid var(--fcc);border-radius:0!important;background:#fff}
.fc-metric .fc-f-result i{color:var(--muted)}
.fc-metric .fc-f-result span{font-size:8.6pt;color:var(--ink2);line-height:1.65}
.fc-metric .fc-f-result span b{display:inline-block;margin-right:1mm;font-family:var(--serif);
font-size:12pt;font-weight:700;line-height:1.3;color:var(--fcc)}

@media screen and (max-width:760px){
.cover-verdict{padding:3.2mm 3.4mm 3.4mm;border-left-width:2.4mm}
.cover-verdict .cv-v{font-size:11.8pt}
.kpis .kpi-row{grid-template-columns:1fr 1fr}
.kpis .kpi{padding:2.6mm 2.8mm}
.kpis .kpi:nth-child(3){grid-column:1/-1;border-left:1pt solid var(--kpb)}
.pe-title{flex-wrap:wrap;gap:.6mm 2mm}
.pe-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:1.6mm}
.pe-item{padding:2.2mm}
.pe-item b,.pe-item:first-child b{font-size:9pt;line-height:1.66}
.source-sub .h3-plate,.source-sub .h3-plate.long{padding:1.2mm 2.8mm 1.2mm 1.6mm;gap:2mm}
.source-sub .h3-t,.source-sub .h3-plate.long .h3-t{font-size:10pt}
.source-p.point,.lead-p{padding:2.4mm 2.6mm 2.4mm 2.8mm}
.imp-row{grid-template-columns:1fr;gap:1.4mm;padding:2.4mm 2.6mm}
.imp-b{grid-template-columns:14mm minmax(0,1fr);gap:2mm}
.def-row{grid-template-columns:1fr;gap:1.2mm;padding:2.2mm 2.4mm}
.def-k{justify-self:start}
.def-row:has(.def-k.dot){grid-template-columns:6mm minmax(0,1fr);margin-left:0}
.tb-rcs{grid-template-columns:1fr}
.tb-rcs.tb-pillars{grid-template-columns:repeat(2,minmax(0,1fr));gap:2mm}
.tb-kv,.tb-kv:has(> .tb-kv-item:nth-child(4):last-child){grid-template-columns:1fr}
.tb-vd-h{align-items:flex-start}
.fc-grid,.fc-grid.fc-metric{grid-template-columns:1fr}
.fc-metric .fc-body{grid-template-columns:1fr;grid-template-areas:"algo" "score" "result";gap:1.8mm}
.st-row,.st-list .st-row{grid-template-columns:7mm minmax(0,1fr);gap:2.6mm;padding:2.6mm 2.8mm}
.pn-sizhu .sz-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:2mm;padding:2.4mm}
figure.pan-card.pn-sizhu .pan-foot span{grid-template-columns:11mm minmax(0,1fr);font-size:7.4pt}
figure.pan-card .pan-foot{padding:2.4mm 2.6mm}
}
@media screen and (max-width:360px){
.kpis .kpi-row{grid-template-columns:1fr}
.kpis .kpi:nth-child(3){grid-column:auto}
}

/* ===== 品牌典藏版 3.0：克制的纸本编辑设计 × 灵狐主标 ===== */
body[data-shufa]{--ink:#211E1A;--ink2:#443E36;--muted:#7C7368;--faint:#A79D90;
--line:#E4DBCB;--line2:#CDBFA9;--fox:#E07A2F;--fox-deep:#B5521F;--fox-soft:#F9EBDF;
--jade:#9DD3BE;--jade-deep:#2F7F6B;--jade-soft:#ECF5F0;--cinnabar:#B23A2A;
--paper:#FBF8F1;--paper-deep:#F4EFE5;--card:#FFFDF9;--drop:#E9E0D0;--good:#2F7F6B;--bad:#B23A2A;}
body{background:#E5DED2;color:var(--ink);}
.page{background-color:var(--paper);
background-image:radial-gradient(rgba(33,30,26,.025) 1px,transparent 1px),linear-gradient(180deg,#FCF9F3 0%,#F9F5EC 100%);
box-shadow:0 12px 36px rgba(40,30,18,.10);}

/* —— 封面：收藏册式版面 —— */
.brand-cover{display:flex;flex-direction:column;justify-content:space-between;min-height:247mm;
margin:0 0 10mm!important;padding:0 0 2mm!important;border-bottom:0!important;
page-break-after:always;break-after:page;}
.bc-masthead{display:flex;align-items:center;justify-content:space-between;gap:6mm;
padding-bottom:4mm;border-bottom:1pt solid var(--ink);}
.bc-logo{gap:2.6mm}
.bc-logo .logo-mark{width:13mm;height:13mm;flex:0 0 13mm}
.bc-logo .logo-word .bw{font-size:15pt;letter-spacing:.22em}
.bc-logo .logo-word .bs{font-size:6pt;letter-spacing:.34em;margin-top:1mm;color:var(--fox-deep)}
.bc-logo .logo-seal{width:6.4mm;height:6.4mm;flex:0 0 6.4mm;margin-left:.6mm}
.bc-imprint{display:flex;align-items:baseline;gap:2.6mm;font-size:7pt;font-weight:600;
letter-spacing:.28em;color:var(--ink2);white-space:nowrap}
.bc-imprint i{font-style:normal;font-family:var(--serif);font-size:9pt;font-weight:700;
letter-spacing:.14em;color:var(--fox-deep)}
.bc-layout{display:grid;grid-template-columns:minmax(0,1.08fr) minmax(0,.92fr);gap:8mm;
align-items:center;flex:1 1 auto;margin-top:8mm}
.bc-copy{padding:3mm 0 2mm}
.brand-cover .ck{display:flex;align-items:center;gap:3mm;margin:0;padding:0;
background:none;border:0;border-radius:0!important;font-family:var(--sans);font-size:7.2pt;
font-weight:700;letter-spacing:.38em;color:var(--fox-deep)}
.brand-cover .ck::before{content:"";width:9mm;height:1.4pt;background:var(--fox)}
.brand-cover h1{margin:5mm 0 0;font-family:var(--serif);font-size:33pt;font-weight:700;
line-height:1.2;letter-spacing:-.005em;color:var(--ink);text-wrap:balance}
.brand-cover .rule{width:38mm;height:3.8mm;margin:5.4mm 0 4.8mm}
.brand-cover .sub{font-family:var(--serif);font-size:11.6pt;font-weight:600;
line-height:1.6;letter-spacing:.03em;color:var(--ink2)}
.brand-cover .stand{max-width:92mm;margin:5mm 0 0;padding:3mm 0 0;
border-top:1pt dotted var(--line2);font-size:9.4pt;line-height:1.95;color:var(--ink2)}
.brand-cover .stand i{display:inline-block;margin-right:2.2mm;font-style:normal;
font-size:6.8pt;font-weight:700;letter-spacing:.18em;color:var(--fox-deep)}
.brand-cover .cover-verdict{display:block;margin:6mm 0 0;padding:0 0 0 4.6mm;
border:0;border-left:1.6pt solid var(--fox);border-radius:0!important;background:none;box-shadow:none;overflow:visible}
.brand-cover .cover-verdict::after{display:none}
.brand-cover .cover-verdict .cv-l{display:inline-flex;align-items:center;gap:2mm;
writing-mode:horizontal-tb;width:auto;padding:0;background:none;color:var(--fox-deep);
font-family:var(--sans);font-size:6.8pt;font-weight:700;letter-spacing:.24em;line-height:1.5}
.brand-cover .cover-verdict .cv-l::before{content:"";width:1.4mm;height:1.4mm;
border-radius:0!important;background:var(--fox)}
.brand-cover .cover-verdict .cv-v{margin:2mm 0 0;padding:0;font-family:var(--serif);
font-size:13.2pt;font-weight:600;line-height:1.86;color:var(--ink);letter-spacing:.01em;text-wrap:pretty}
.bc-art{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;
margin:0;min-height:118mm}
.bc-art::before{content:"";position:absolute;left:50%;top:50%;width:88mm;max-width:100%;height:auto;aspect-ratio:1;
transform:translate(-50%,-54%);border-radius:0!important;border:1pt dashed rgba(181,82,31,.26);
background:radial-gradient(circle at 38% 32%,rgba(255,255,255,.95),var(--fox-soft) 68%,rgba(249,235,223,.22) 72%,transparent 73%);
z-index:0}
.bc-art img{position:relative;z-index:1;display:block;width:100%;max-width:92mm;height:auto;
object-fit:contain;mix-blend-mode:multiply}
.bc-art figcaption{position:relative;z-index:1;display:flex;align-items:center;gap:2.4mm;margin-top:2mm;
font-size:7pt;letter-spacing:.08em;color:var(--muted)}
.bc-art figcaption::before{content:"";width:8mm;height:.8pt;background:var(--line2)}
.bc-art figcaption i{font-style:normal;font-weight:700;letter-spacing:.14em;color:var(--fox-deep)}
.bc-seal{position:absolute;right:2mm;top:50%;bottom:auto;z-index:2;display:flex;flex-direction:column;
align-items:center;justify-content:center;width:13.5mm;height:13.5mm;border-radius:0!important;
background:var(--cinnabar);color:#FBF4E7;font-family:var(--serif);font-size:8pt;font-weight:700;
line-height:1.22;letter-spacing:.08em;transform:translateY(25mm) rotate(-3.5deg);
box-shadow:inset 0 0 0 .5mm rgba(255,255,255,.28),0 1mm 2.4mm rgba(120,40,24,.18)}
.brand-cover .kpis{display:block;margin-top:6mm}
.brand-cover .kpi-row{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;
padding-top:3.2mm;border-top:1pt solid var(--ink);border-bottom:0}
.brand-cover .kpi{padding:0 5mm!important;background:none!important;border:0!important;
border-left:1pt solid var(--line2)!important;border-radius:0!important;box-shadow:none!important}
.brand-cover .kpi:first-child{padding-left:0!important;border-left:0!important}
.brand-cover .kpi .l{display:flex;align-items:center;gap:1.6mm;color:var(--fox-deep);
font-size:6.6pt;font-weight:700;letter-spacing:.2em}
.brand-cover .kpi .l::before{content:"";width:2mm;height:2mm;border-radius:0!important;background:var(--fox)}
.brand-cover .kpi .v{margin-top:1mm;font-family:var(--serif);font-size:10.8pt;font-weight:700;
line-height:1.45;color:var(--ink)}
.brand-cover .kpi .s{margin-top:.6mm;font-size:6.5pt;color:var(--muted)}
.bc-colophon{display:flex;justify-content:space-between;gap:4mm;margin-top:5mm;padding-top:2.4mm;
border-top:1pt dotted var(--line2);font-size:6.6pt;letter-spacing:.14em;color:var(--muted)}

/* —— 章题：大留白 + 朱印 + 淡墨大写章序 —— */
h2{position:relative!important;display:block!important;margin:16mm 0 7mm!important;
padding:8.5mm 0 0!important;border:0!important;border-top:2pt solid var(--ink)!important;
font-family:var(--serif)!important;font-size:21pt!important;font-weight:700!important;
letter-spacing:.06em!important;line-height:1.4!important;color:var(--ink)!important;
overflow:hidden;break-after:avoid}
h2::before{content:"第 " counter(sec,cjk-ideographic) " 章";display:block!important;
width:auto!important;height:auto!important;flex:none!important;margin:0 0 2.6mm!important;
padding:0!important;border:0!important;border-radius:0!important;background:none!important;
box-shadow:none!important;font-family:var(--sans)!important;font-size:7.2pt!important;
font-weight:700!important;letter-spacing:.4em!important;color:var(--fox-deep)!important;line-height:1!important}
h2::after{content:counter(sec,decimal-leading-zero)!important;display:block!important;position:absolute;
right:0;top:1mm;width:auto!important;height:auto!important;margin:0!important;padding:0!important;
border:0!important;font-family:var(--serif)!important;font-size:60pt!important;font-weight:700!important;
line-height:1!important;letter-spacing:0!important;color:rgba(224,122,47,.20)!important;z-index:0;pointer-events:none}
h2 .h2-t{position:relative;z-index:1;display:block;font-family:var(--serif);
font-size:21pt;letter-spacing:.07em;line-height:1.4}
h2 .h2-t::before{content:"爻";display:inline-flex;align-items:center;justify-content:center;
width:7.4mm;height:7.4mm;margin-right:3.2mm;vertical-align:.8mm;border-radius:0!important;
background:var(--cinnabar);color:#FBF4E7;font-family:var(--serif);font-size:9.4pt;
font-weight:700;letter-spacing:0;line-height:1;box-shadow:inset 0 0 0 .35mm rgba(255,255,255,.28)}
h2 .h2-sub{position:relative;z-index:1;display:block;margin-top:2.2mm!important;
font-family:var(--sans)!important;font-size:8.2pt!important;font-weight:400!important;
letter-spacing:.06em!important;color:var(--muted)!important;line-height:1.7!important}

/* —— 小节题：去掉色块，回归衬线 + 发丝线 —— */
h3.source-sub{margin:9mm 0 3.6mm!important;display:block!important}
.source-sub .h3-plate,.source-sub .h3-plate.long{display:flex!important;align-items:baseline;
gap:2.6mm;width:100%;padding:0 0 1.8mm!important;background:transparent!important;
border:0!important;border-bottom:.8pt solid var(--line2)!important;border-radius:0!important;
clip-path:none!important;box-shadow:none!important}
.source-sub .h3-n,.source-sub .h3-plate.long .h3-n{min-width:0!important;padding:0!important;
background:transparent!important;border:0!important;border-radius:0!important;color:var(--fox-deep)!important;
font-family:var(--num)!important;font-size:8pt!important;font-weight:700!important;
letter-spacing:.06em!important;line-height:1.5!important;opacity:1!important}
.source-sub .h3-t,.source-sub .h3-plate.long .h3-t{color:var(--ink)!important;
font-family:var(--serif)!important;font-size:12.8pt!important;font-weight:700!important;
letter-spacing:.04em!important;line-height:1.5!important}

/* —— 尾声：收藏册落款 —— */
.brand-end{position:relative;display:grid;grid-template-columns:44mm minmax(0,1fr);gap:8mm;
align-items:center;margin:13mm 0 4mm;padding:7mm 0 0;border-top:2pt solid var(--ink);
page-break-inside:avoid;break-inside:avoid}
.brand-end::before{content:"尾声";position:absolute;right:0;top:5mm;font-family:var(--sans);
font-size:7pt;font-weight:700;letter-spacing:.34em;color:var(--fox-deep)}
.be-art{display:flex;align-items:center;justify-content:center}
.be-art img{display:block;width:100%;max-width:44mm;height:auto;object-fit:contain;mix-blend-mode:multiply}
.be-kicker{font-size:7pt;font-weight:700;letter-spacing:.24em;color:var(--fox-deep)}
.be-title{margin:2.4mm 0 0;font-family:var(--serif);font-size:16pt;font-weight:700;
line-height:1.65;letter-spacing:.03em;color:var(--ink)}
.be-sign{display:flex;align-items:center;gap:2.4mm;margin-top:3.6mm;font-size:7.4pt;
letter-spacing:.14em;color:var(--ink2)}
.be-stamp{display:inline-flex;align-items:center;justify-content:center;width:6.4mm;height:6.4mm;
border-radius:0!important;background:var(--cinnabar);color:#FBF4E7;font-family:var(--serif);
font-size:8.4pt;font-weight:700}
footer{margin-top:8mm;padding-top:3mm;border-top:1pt solid var(--line2);
font-size:7.8pt;line-height:1.9;color:var(--muted)}
.wm{display:none}

/* —— 全册统一：收敛杂色与厚阴影，统一为品牌五色 —— */
.pe-item:nth-child(3){--pec:#9A762B;--pes:#F7F1E2}
.pe-item:nth-child(4){--pec:#75695B;--pes:#F1EEE8}
.pe-item:nth-child(5){--pec:#B23A2A;--pes:#FBEDEA}
.tb-kv-item:nth-child(4n+3){--kvc:#9A762B;--kvs:#F7F1E2;--kvb:#E0CE9F}
.tb-kv-item:nth-child(4n+4){--kvc:#75695B;--kvs:#F1EEE8;--kvb:#D8D0C3}
.fc:nth-child(4n+3){--fcc:#9A762B;--fcs:#F7F1E2;--fcb:#E0CE9F}
.fc:nth-child(4n+4){--fcc:#75695B;--fcs:#F1EEE8;--fcb:#D8D0C3}
.tb-rc:nth-child(4n+3){--rcc:#9A762B;--rcs:#F7F1E2;--rcb:#E0CE9F}
.tb-rc:nth-child(4n+4){--rcc:#75695B;--rcs:#F1EEE8;--rcb:#D8D0C3}
.pn-sizhu .sz-pillar:nth-child(2){--pc:#9A762B;--ps:#F7F1E2;--pb:#E0CE9F}
.pn-sizhu .sz-pillar:nth-child(4){--pc:#75695B;--ps:#F1EEE8;--pb:#D8D0C3}
.rcp:nth-child(2){--pc:#9A762B;--ps:#F7F1E2;--pb:#E0CE9F}
.rcp:nth-child(4){--pc:#75695B;--ps:#F1EEE8;--pb:#D8D0C3}
.pan-essence,.verdict-card,.source-p.point,.lead-p,.tb-kv-item,.tb-vd,.fc,.st-row,
.tb-pillars .rcp,.pn-sizhu .sz-pillar,.imp-row,.def-row,figure.pan-card,.kpis .kpi,.tb-rcs .rcp{
border-radius:0!important;box-shadow:0 .7mm 2mm rgba(46,36,24,.05)!important}
.tb-rc{border-radius:0!important;box-shadow:0 .7mm 2mm rgba(46,36,24,.05)!important}
.tb-kv-item,.fc,.tb-rc{border-top-width:1.8pt}
.pe-item,.pe-item:first-child{box-shadow:none!important}
.verdict-card,.pan-essence,figure.pan-card,.source-p.point,.lead-p{background-color:var(--card)}
.meta-strip{border-bottom:1pt solid var(--line);margin-top:2mm}
.final-verdict{border-radius:0!important;box-shadow:0 .7mm 2mm rgba(46,36,24,.05)!important}

@media screen and (max-width:760px){
.brand-cover{min-height:0;padding-bottom:6mm!important}
.bc-layout{grid-template-columns:1fr;gap:5mm;margin-top:7mm}
.bc-art{order:-1;min-height:0}
.bc-art::before{width:66mm;height:66mm}
.bc-art img{max-width:64mm}
.bc-seal{right:calc(50% - 36mm);top:50%;bottom:auto;width:11.5mm;height:11.5mm;font-size:7pt;transform:translateY(16mm) rotate(-3.5deg)}
.brand-cover h1{font-size:24pt}
.brand-cover .cover-verdict .cv-v{font-size:11.6pt}
.brand-cover .kpi-row{grid-template-columns:1fr;gap:0}
.brand-cover .kpi{padding:2.2mm 0 0!important;border-left:0!important;border-top:1pt dotted var(--line2)!important}
.brand-cover .kpi:first-child{padding-top:0!important;border-top:0!important}
.bc-colophon{flex-direction:column;gap:1mm}
h2{font-size:17pt!important;margin:12mm 0 5.5mm!important;padding-top:7mm!important}
h2::after{font-size:42pt!important;top:4mm}
h2 .h2-t{font-size:17pt!important}
.source-sub .h3-plate,.source-sub .h3-plate.long{display:block!important;flex-wrap:wrap;gap:.6mm 2.6mm}
.source-sub .h3-t,.source-sub .h3-plate.long .h3-t{display:block!important;width:100%;font-size:10.6pt!important;min-width:0;letter-spacing:0!important;white-space:normal!important;overflow-wrap:anywhere}
.source-sub .h3-s{display:block;margin:1mm 0 0!important;text-align:left!important;white-space:normal!important;overflow-wrap:anywhere}
.brand-end{grid-template-columns:1fr;gap:4mm;margin-top:9mm}
.be-art img{max-width:52mm}
.be-title{font-size:13.6pt}
}
@media print{
.brand-cover{min-height:auto;page-break-after:always;break-after:page}
.brand-end{page-break-inside:avoid;break-inside:avoid}
}
/* ===== 品牌视觉 4.0：纯白纸本 · 黑白狐橙青玉 · 去黄去卡片堆叠 ===== */
body[data-shufa]{--ink:#151515;--ink2:#3E403E;--muted:#767B77;--faint:#A6ABA5;
--line:#E5E7E3;--line2:#D3D7D1;--fox:#F06A22;--fox-deep:#C84E12;--fox-soft:#FFF1E8;
--jade:#2B9B7C;--jade-deep:#1E7A60;--jade-soft:#EAF7F1;--cinnabar:#D64030;
--paper:#FFFFFF;--paper-deep:#F6F7F5;--card:#FFFFFF;--drop:#E3E5E0;--good:#1E7A60;--bad:#C83228;}
body{background:#EEF0EC;color:var(--ink);}
.page{background:#fff;background-image:none;box-shadow:0 10px 34px rgba(20,24,20,.07);}

/* —— 封面：白纸 + 青玉薄荷色圆场，不再发黄 —— */
.brand-cover{background:transparent}
.bc-masthead{border-bottom-color:var(--ink)}
.bc-logo .logo-word .bs,.brand-cover .ck,.bc-imprint i,.bc-art figcaption i{color:var(--fox-deep)}
.brand-cover .ck::before{background:var(--fox)}
.bc-art::before{width:100%;max-width:100mm;height:auto;aspect-ratio:1;border:0;
background:linear-gradient(145deg,#EAF7F1 0%,#D9F1E7 100%)}
.bc-art img{width:calc(100% - 4mm);max-width:93mm;height:auto;aspect-ratio:1;object-fit:contain;
border-radius:0!important;background:#fff;padding:1mm;border:1pt solid #E2EFE9;box-shadow:none;mix-blend-mode:normal}
.brand-cover .cover-verdict{border-left-color:var(--fox)}
.brand-cover .cover-verdict .cv-l,.brand-cover .kpi .l,.brand-cover .stand i{color:var(--fox-deep)}
.brand-cover .cover-verdict .cv-l::before,.brand-cover .kpi .l::before{background:var(--fox)}
.bc-colophon{border-top-color:var(--line)}
.bc-seal{background:var(--cinnabar);box-shadow:inset 0 0 0 .5mm rgba(255,255,255,.28)}

/* —— 章题 / 尾声 —— */
h2::after{color:rgba(240,106,34,.14)!important}
.brand-end{border-top-color:var(--ink)}
.be-art{position:relative}
.be-art::before{content:"";position:absolute;left:50%;top:50%;width:36mm;height:36mm;
transform:translate(-50%,-50%);border-radius:0!important;background:var(--jade-soft);z-index:0}
.be-art img{position:relative;z-index:1;max-width:42mm}
.be-kicker,.be-stamp{color:#fff}
.be-kicker{color:var(--fox-deep)}
.be-stamp{background:var(--cinnabar)}
footer{border-top-color:var(--line);color:var(--muted)}

/* —— 全局去“小卡片”：白底、细线、零阴影、轻圆角 —— */
.pan-essence{background:#fff!important;border:1pt solid var(--line)!important;border-top:0!important;
border-radius:0!important;box-shadow:none!important;padding:4mm!important}
.pe-title{color:var(--ink)}
.pe-title::before{background:var(--fox);width:2.6mm;height:2.6mm}
.pe-item{background:#fff!important;border:.8pt solid var(--line)!important;border-top:0!important;
border-radius:0!important;box-shadow:none!important}
.pe-item::before{height:2.2pt}
.pe-item:first-child{background:#fff!important;border-color:var(--fox)!important;box-shadow:none!important}
.pe-item span{background:var(--pes)!important;color:var(--pec)!important}
.pe-item:nth-child(1){--pec:var(--fox-deep);--pes:var(--fox-soft)}
.pe-item:nth-child(2){--pec:var(--jade-deep);--pes:var(--jade-soft)}
.pe-item:nth-child(3){--pec:#3C6F7A;--pes:#EDF4F6}
.pe-item:nth-child(4){--pec:#6E726D;--pes:#F1F2F0}
.pe-item:nth-child(5){--pec:var(--cinnabar);--pes:#FCEEEC}
.pe-item b,.pe-item:first-child b{color:var(--ink)}
.pe-item:first-child b{color:var(--fox-deep)}

.source-p.point{background:#fff!important;border:1pt solid var(--line)!important;
border-left:2.4pt solid var(--lpc)!important;border-radius:0!important;box-shadow:none!important}
.lead-p{background:#fff!important;border:1pt solid var(--line)!important;
border-left:2.4pt solid var(--jade-deep)!important;border-radius:0!important;box-shadow:none!important}
.verdict-card{background:#fff!important;border:1pt solid var(--line)!important;
border-left:2.4pt solid var(--fox)!important;border-radius:0!important;box-shadow:none!important}
.vc-head,.vc-head[data-k*="术语"]{background:#FAFBF9!important;border-bottom-color:var(--line)!important}
.vc-body{background:#fff!important}

.tb-kv-item,.fc,.tb-rc,.tb-vd,.tb-kv-item,.fc-metric .fc{
background:#fff!important;border:1pt solid var(--line)!important;border-radius:0!important;box-shadow:none!important}
.tb-kv-item:nth-child(4n+1),.fc:nth-child(4n+1),.tb-rc:nth-child(4n+1){
--kvc:var(--fox-deep);--kvs:var(--fox-soft);--fcc:var(--fox-deep);--fcs:var(--fox-soft);--fcb:var(--fox);
--rcc:var(--fox-deep);--rcs:var(--fox-soft);--rcb:var(--fox)}
.tb-kv-item:nth-child(4n+2),.fc:nth-child(4n+2),.tb-rc:nth-child(4n+2){
--kvc:var(--jade-deep);--kvs:var(--jade-soft);--fcc:var(--jade-deep);--fcs:var(--jade-soft);--fcb:#9FDCC8;
--rcc:var(--jade-deep);--rcs:var(--jade-soft);--rcb:#9FDCC8}
.tb-kv-item:nth-child(4n+3),.fc:nth-child(4n+3),.tb-rc:nth-child(4n+3){
--kvc:#3C6F7A;--kvs:#EDF4F6;--fcc:#3C6F7A;--fcs:#EDF4F6;--fcb:#B9D5DB;
--rcc:#3C6F7A;--rcs:#EDF4F6;--rcb:#B9D5DB}
.tb-kv-item:nth-child(4n+4),.fc:nth-child(4n+4),.tb-rc:nth-child(4n+4){
--kvc:#6E726D;--kvs:#F1F2F0;--fcc:#6E726D;--fcs:#F1F2F0;--fcb:#D4D7D2;
--rcc:#6E726D;--rcs:#F1F2F0;--rcb:#D4D7D2}
.tb-kv-item{border-top:1.8pt solid var(--kvc)!important;padding:3mm 3.4mm 3.2mm!important}
.tb-kv-item::after{color:var(--kvc);opacity:.26}
.tb-kv-item i{background:var(--kvs);color:var(--kvc)}
.tb-kv-note{border-top-color:var(--line)}
.tb-rc,.fc{border-top:1.8pt solid var(--rcc,var(--fcc))!important}
.tb-rc-k,.fc header,.tb-vd-h{background:#FAFBF9!important;border-bottom-color:var(--line)!important}
.tb-vd{border-left:2.4pt solid var(--vdc)!important}
.fc-metric .fc::before{background:linear-gradient(90deg,var(--fcc),var(--fcb))}
.fc-metric .fc header{background:#FAFBF9!important}
.fc-metric .fc-f-algo{background:#FAFBF9!important;border-color:var(--line)!important}
.fc-metric .fc-f-score{background:var(--fcs)!important;border-color:var(--fcb)!important}
.fc-metric .fc-f-result{background:#fff!important;border-color:var(--line)!important;border-left:2.4pt solid var(--fcc)!important}

figure.pan-card{background:#fff!important;border:1pt solid var(--line)!important;border-radius:0!important;box-shadow:none!important}
figure.pan-card .pan-cap{background:#FAFBF9!important;border-bottom-color:var(--line)!important;color:var(--ink)!important}
figure.pan-card .pan-foot{background:#FAFBF9!important;border-top-color:var(--line)!important}
figure.pan-card .pan-foot span{background:#fff!important;border-color:var(--line)!important}
.pn-sizhu .sz-grid{background:#fff!important}
.pn-sizhu .sz-pillar{background:#fff!important;border-color:var(--line)!important;
border-top:2.4pt solid var(--pc)!important;border-radius:0!important;box-shadow:none!important}
.pn-sizhu .sz-pillar.day{background:#FFF9F5!important;border-color:var(--fox)!important}
.pn-sizhu .sz-pillar:nth-child(1),.rcp:nth-child(1){--pc:var(--jade-deep);--ps:var(--jade-soft);--pb:#9FDCC8}
.pn-sizhu .sz-pillar:nth-child(2),.rcp:nth-child(2){--pc:#3C6F7A;--ps:#EDF4F6;--pb:#B9D5DB}
.pn-sizhu .sz-pillar:nth-child(3),.pn-sizhu .sz-pillar.day,.rcp:nth-child(3){--pc:var(--fox-deep);--ps:var(--fox-soft);--pb:var(--fox)}
.pn-sizhu .sz-pillar:nth-child(4),.rcp:nth-child(4){--pc:#6E726D;--ps:#F1F2F0;--pb:#D4D7D2}
.tb-rcs.tb-pillars .rcp,.rcp{background:#fff!important;border:1pt solid var(--line)!important;
border-top:2.4pt solid var(--pc)!important;border-radius:0!important;box-shadow:none!important}
.rcp:nth-child(3){background:#FFF9F5!important;border-color:var(--fox)!important}
.rcp:nth-child(3) .rcp-name{color:var(--fox-deep)}
.rcp-top{padding-top:3.2mm}

.st-list{gap:0!important;border:1pt solid var(--line)!important;border-radius:0!important;
overflow:hidden!important;background:#fff!important}
.st-row,.st-list .st-row{background:#fff!important;border:0!important;border-left:2.4pt solid var(--stc)!important;
border-bottom:1pt solid var(--line)!important;border-radius:0!important;box-shadow:none!important;padding:3.4mm 3.8mm!important}
.st-row:last-child{border-bottom:0!important}
.st-row.warn,.st-list .st-row.warn{background:#FFFBF7!important;border:0!important;
border-left:2.4pt solid var(--stc)!important;border-bottom:1pt solid var(--line)!important}
.st-row.bad{background:#FFFAF9!important}
.st-row p b:first-child{display:flex!important;align-items:center;gap:1.6mm;width:auto!important;
background:transparent!important;padding:0!important;border-radius:0!important;
font-size:8.8pt!important;letter-spacing:.08em!important;color:var(--stc)!important;line-height:1.6!important}
.st-row p b:first-child::before{content:"";width:1.8mm;height:1.8mm;border-radius:0!important;background:var(--stc)}
.st-list .st-row.ok .st-i,.st-list .st-row.warn .st-i,.st-list .st-row.bad .st-i{box-shadow:none!important}

.def-list{display:block!important;border:1pt solid var(--line)!important;border-radius:0!important;
overflow:hidden!important;background:#fff!important;box-shadow:none!important}
.def-list.bound{border-color:var(--line)!important}
.def-row,.imp-row,.def-list.bound .def-row{background:#fff!important;border:0!important;
border-bottom:1pt solid var(--line)!important;border-radius:0!important;box-shadow:none!important;
margin:0!important;padding:2.6mm 3.8mm!important;border-left:0!important}
.def-row:last-child,.def-list.bound .def-row:last-child{border-bottom:0!important}
.def-row{display:grid!important;grid-template-columns:auto minmax(0,1fr)!important;gap:3.4mm!important;align-items:baseline!important}
.def-row:has(.def-k.dot){margin-left:0!important;padding-left:10mm!important;background:#FAFBF9!important;
border-left:0!important;border-bottom:1pt solid var(--line)!important}
.def-k{background:var(--paper-deep)!important;color:var(--ink2)!important;border-radius:0!important;
font-size:7pt!important;letter-spacing:.06em!important;padding:.6mm 2mm!important}
.def-list.bound .def-row{background:#FFFAF8!important}
.def-list.bound .def-k{background:#FCEEEC!important;color:var(--bad)!important}
.def-k.dot{background:transparent!important;color:var(--fox-deep)!important}
.def-v{font-size:9pt!important;line-height:1.85!important}

/* —— 盘面影响总表：合并为一张影响权重图谱，不再小方块堆叠 —— */
.imp-list{display:block!important;margin:3mm 0 5mm!important;padding:0!important;
border:1pt solid var(--line)!important;border-radius:0!important;background:#fff!important;
overflow:hidden!important;box-shadow:none!important;counter-reset:imp}
.imp-overview{padding:3.6mm 4mm 3.2mm;border-bottom:1pt solid var(--line);background:#FAFBF9}
.imp-ov-main{display:flex;align-items:baseline;justify-content:space-between;gap:3mm;flex-wrap:wrap;margin-bottom:2.2mm}
.imp-ov-kicker{display:inline-flex;align-items:center;gap:1.8mm;font-size:7pt;font-weight:700;
letter-spacing:.22em;color:var(--ink)}
.imp-ov-kicker::before{content:"";width:1.8mm;height:1.8mm;border-radius:0!important;background:var(--fox)}
.imp-ov-total{font-size:6.8pt;letter-spacing:.08em;color:var(--muted)}
.imp-ov-bar{display:flex;height:2.2mm;border-radius:0!important;overflow:hidden;background:var(--paper-deep);gap:0}
.imp-ov-bar i{display:block;height:100%}
.imp-ov-bar i.foxt{background:var(--fox)}
.imp-ov-bar i.jade{background:var(--jade)}
.imp-ov-bar i.blue{background:#3C6F7A}
.imp-ov-bar i.mute{background:#C4C8C3}
.imp-ov-legend{display:flex;flex-wrap:wrap;gap:1.6mm 5mm;margin-top:2mm;font-size:7pt;color:var(--ink2)}
.imp-ov-legend span{display:inline-flex;align-items:center;gap:1.5mm;font-weight:600;color:var(--muted)}
.imp-ov-legend span i{width:1.9mm;height:1.9mm;border-radius:0!important;background:currentColor}
.imp-ov-legend span.foxt i{background:var(--fox)}
.imp-ov-legend span.jade i{background:var(--jade)}
.imp-ov-legend span.blue i{background:#3C6F7A}
.imp-ov-legend span.mute i{background:#C4C8C3}
.imp-ov-legend b{font-family:var(--num);font-size:8.4pt;color:var(--ink)}
.imp-head{display:grid;grid-template-columns:50mm 24mm minmax(0,1fr);gap:0 4mm;
padding:2mm 4mm 1.8mm 11mm;border-bottom:1pt solid var(--line2);background:#fff;
font-size:6.4pt;font-weight:700;letter-spacing:.16em;color:var(--faint)}
.imp-row{--impc:#8A8F89;position:relative!important;display:grid!important;
grid-template-columns:50mm 24mm minmax(0,1fr)!important;gap:0 4mm!important;align-items:start!important;
padding:3mm 4mm 3mm 11mm!important;margin:0!important;border:0!important;border-bottom:1pt solid var(--line)!important;
border-radius:0!important;background:#fff!important;box-shadow:none!important}
.imp-row:last-child{border-bottom:0!important}
.imp-row:has(.imp-tag.foxt){--impc:var(--fox-deep)}
.imp-row:has(.imp-tag.jade){--impc:var(--jade-deep)}
.imp-row:has(.imp-tag.blue){--impc:#3C6F7A}
.imp-row:has(.imp-tag.mute){--impc:#8A8F89}
.imp-row::before{counter-increment:imp;content:counter(imp,decimal-leading-zero);position:absolute;
left:4mm;top:3.2mm;font-family:var(--num);font-size:6.6pt;font-weight:700;color:var(--faint);letter-spacing:.04em}
.imp-row::after{content:"";position:absolute;left:0;top:0;bottom:0;width:2.4pt;background:var(--impc);opacity:.9}
.imp-h{grid-column:1;min-width:0}
.imp-h b{display:block!important;font-family:var(--serif);font-size:9.4pt;font-weight:700;
line-height:1.55;color:var(--ink)}
.imp-h b::before{display:none!important}
.imp-h span{display:block;margin-top:.6mm;font-size:7.4pt;line-height:1.6;color:var(--muted);overflow-wrap:anywhere}
.imp-b{display:contents!important}
.imp-b .imp-tag,.imp-tag{grid-column:2;display:inline-flex!important;align-items:center;gap:1.5mm;
justify-self:start;align-self:start;width:auto!important;margin:0!important;padding:0!important;
border:0!important;border-radius:0!important;background:transparent!important;box-shadow:none!important;
color:var(--impc)!important;font-family:var(--sans);font-size:7.9pt!important;font-weight:700!important;
letter-spacing:.08em!important;line-height:1.7!important;white-space:nowrap!important}
.imp-tag::before{content:"";width:2mm;height:2mm;border-radius:0!important;background:var(--impc)}
.imp-b p,.imp-b>span:not(.imp-tag){grid-column:3;min-width:0;font-size:8.7pt!important;
line-height:1.78!important;color:var(--ink2)!important;margin:0!important;overflow-wrap:anywhere}
.imp-more{margin:0 0 4.6mm!important;padding:0!important;border:1pt solid var(--line)!important;
border-radius:0!important;background:#fff!important;overflow:hidden}
.imp-more summary{padding:3mm 4mm!important;color:var(--fox-deep)!important;font-size:8.2pt!important;font-weight:700!important}
.imp-more[open] summary{border-bottom:1pt solid var(--line)}
.imp-more .imp-list{margin:0!important;border:0!important;border-radius:0!important;counter-reset:imp}
.imp-more .imp-row{grid-template-columns:46mm 22mm minmax(0,1fr)!important;background:#fff!important}
.imp-more .imp-row::before{display:none}
.imp-more .imp-row{padding-left:4mm!important}

@media screen and (max-width:760px){
.page{background:#fff}
.bc-art::before{width:70mm;max-width:100%;height:auto}
.bc-art img{width:64mm;max-width:64mm;height:auto}
.imp-head{display:none}
.imp-row{grid-template-columns:1fr!important;gap:1.4mm!important;padding:3mm 3.4mm 3.2mm 9mm!important}
.imp-h,.imp-b .imp-tag,.imp-b p,.imp-b>span:not(.imp-tag){grid-column:1!important}
.imp-row::before{left:3.4mm;top:3.2mm}
.imp-more .imp-row{grid-template-columns:1fr!important;padding-left:9mm!important}
.def-row{grid-template-columns:1fr!important;gap:1.2mm!important}
.def-row:has(.def-k.dot){padding-left:7mm!important}
}
/* ===== 品牌视觉 5.0：独立艺术书 / 硬朗网格 / 零圆角 · 贴近青玉灵狐 ===== */
*,*::before,*::after{border-radius:0!important}
body[data-shufa]{--ink:#1C1916;--ink2:#3F3B36;--muted:#7A7670;--faint:#AAA59D;
--line:#E3E5E1;--line2:#C9CEC8;--fox:#EE7B3A;--fox-deep:#C2531B;--fox-soft:#FFF0E6;
--jade:#9FDCC6;--jade-deep:#24765F;--jade-soft:#EAF7F2;--cinnabar:#D5432F;
--paper:#FFFFFF;--paper-deep:#F5F6F4;--card:#FFFFFF;--drop:#E3E5E1;--good:#24765F;--bad:#C83228;}
body{background:#ECEEEA;color:var(--ink);}
.page{background:#fff;background-image:none;box-shadow:0 8px 30px rgba(18,22,18,.07);border-top:4px solid var(--ink)}
a{text-decoration-thickness:1px;text-underline-offset:3px}

/* —— 封面：独立杂志海报，硬朗网格，白底直出灵狐 —— */
.brand-cover{position:relative;display:flex;flex-direction:column;justify-content:space-between;
min-height:246mm;background:#fff;padding-top:1mm!important}
.bc-masthead{border-bottom:2px solid var(--ink);padding-bottom:3.2mm}
.bc-logo .logo-word .bw{font-family:var(--serif);font-weight:900;letter-spacing:.16em}
.bc-logo .logo-word .bs{font-family:var(--sans);color:var(--fox-deep);letter-spacing:.32em}
.bc-imprint span{font-family:var(--sans);font-size:6.8pt;letter-spacing:.2em;color:#fff;
background:var(--ink);padding:1.1mm 2.4mm 1mm}
.bc-imprint i{font-style:normal;font-family:var(--sans);font-size:7pt;font-weight:800;
letter-spacing:.18em;color:var(--fox-deep)}
.bc-layout{grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:7mm;margin-top:4mm;flex:0 1 auto;align-items:center}
.bc-copy{padding:4mm 0 2mm}
.brand-cover .ck{display:inline-flex;align-items:center;gap:2.4mm;font-family:var(--sans);
font-size:6.8pt;font-weight:800;letter-spacing:.34em;color:var(--fox-deep);
border-left:3px solid var(--fox);padding-left:2.4mm}
.brand-cover .ck::before{display:none}
.brand-cover h1{margin:4.6mm 0 0;font-family:var(--serif);font-size:38pt;font-weight:900;
line-height:1.14;letter-spacing:-.02em;color:var(--ink);text-wrap:balance}
.brand-cover .rule{width:32mm;height:3mm;margin:5mm 0 4.6mm}
.brand-cover .sub{font-family:var(--sans);font-size:9.8pt;font-weight:700;letter-spacing:.05em;
color:var(--ink2);line-height:1.6}
.brand-cover .stand{position:relative;max-width:92mm;margin:4.6mm 0 0;padding:2.6mm 0 0 0;
border-top:1px solid var(--ink);font-family:var(--serif);font-size:9.4pt;line-height:1.95;color:var(--ink2)}
.brand-cover .stand i{display:inline-block;margin-right:2.4mm;padding:.3mm 1.6mm;background:var(--ink);color:#fff;
font-style:normal;font-family:var(--sans);font-size:6.2pt;font-weight:700;letter-spacing:.16em;vertical-align:.5mm}
.brand-cover .cover-verdict{margin:5.4mm 0 0;padding:0 0 0 4mm;border-left:3px solid var(--fox)}
.brand-cover .cover-verdict .cv-l{font-family:var(--sans);font-size:6.4pt;font-weight:800;
letter-spacing:.22em;color:var(--fox-deep);gap:1.8mm}
.brand-cover .cover-verdict .cv-v{margin-top:1.8mm;font-family:var(--serif);font-size:14pt;font-weight:700;
line-height:1.82;color:var(--ink)}
.bc-art{position:relative;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;
min-height:0;margin:0;padding:0}
.bc-art::before{content:"";position:absolute;left:-3mm;bottom:6mm;width:24mm;height:24mm;
background:var(--jade);border:0;border-radius:0!important;transform:none;aspect-ratio:auto;max-width:none;height:24mm;z-index:0}
.bc-art::after{content:"";position:absolute;right:1mm;top:2mm;width:12mm;height:12mm;
border:1.5px solid var(--fox);z-index:0}
.bc-art img{position:relative;z-index:1;display:block;width:100%;max-width:96mm;height:auto;aspect-ratio:auto;
object-fit:contain;border:0!important;background:transparent!important;padding:0!important;
border-radius:0!important;box-shadow:none!important;mix-blend-mode:multiply!important}
.bc-art figcaption{position:relative;z-index:2;align-self:center;margin-top:1.8mm;font-family:var(--sans);
font-size:6.4pt;letter-spacing:.12em;color:var(--muted)}
.bc-art figcaption i{font-style:normal;font-weight:800;color:var(--fox-deep);letter-spacing:.16em}
.bc-art figcaption::before{width:6mm;height:1px;background:var(--ink)}
.bc-seal{right:0;top:auto;bottom:9mm;width:14mm;height:14mm;border:1.5px solid var(--ink);
background:var(--cinnabar);box-shadow:3px 3px 0 var(--ink)!important;
transform:rotate(-2.5deg)}
.brand-cover .kpis{margin-top:3mm}
.brand-cover .kpi-row{border-top:2px solid var(--ink);border-bottom:1px solid var(--ink);
padding:3mm 0 3.2mm;gap:0}
.brand-cover .kpi{padding:0 4.6mm!important;border-left:1px solid var(--line2)!important}
.brand-cover .kpi:first-child{padding-left:0!important;border-left:0!important}
.brand-cover .kpi .l{font-family:var(--sans);font-size:6.2pt;font-weight:800;letter-spacing:.2em;color:var(--ink)}
.brand-cover .kpi .l::before{width:1.8mm;height:1.8mm;background:var(--fox)}
.brand-cover .kpi .v{font-family:var(--serif);font-size:11.4pt;font-weight:800;color:var(--ink)}
.brand-cover .kpi .s{font-family:var(--sans);font-size:6.2pt;color:var(--muted);letter-spacing:.04em}
.bc-colophon{border-top:1px solid var(--ink);padding-top:2.2mm;font-family:var(--sans);
font-size:6pt;letter-spacing:.16em;color:var(--muted)}

/* —— 章题：大黑线 + 橙色方章数字 —— */
h2{margin:15mm 0 7mm!important;padding:8mm 0 0!important;border-top:2px solid var(--ink)!important}
h2::before{content:"第 " counter(sec,cjk-ideographic) " 章";display:block!important;margin:0 0 2.4mm!important;
font-family:var(--sans)!important;font-size:6.8pt!important;font-weight:800!important;
letter-spacing:.4em!important;color:var(--fox-deep)!important}
h2::after{content:counter(sec,decimal-leading-zero)!important;position:absolute!important;right:0!important;top:4mm!important;
display:flex!important;align-items:center;justify-content:center;width:16mm!important;height:16mm!important;
background:var(--fox)!important;color:#fff!important;font-family:var(--sans)!important;font-size:14pt!important;
font-weight:900!important;letter-spacing:.01em!important;line-height:1!important;opacity:1!important;
box-shadow:3px 3px 0 var(--ink);border:1.5px solid var(--ink);z-index:2}
h2 .h2-t{padding-right:22mm;font-family:var(--serif);font-size:22pt;font-weight:900;letter-spacing:.03em;line-height:1.35}
h2 .h2-t::before{width:7mm;height:7mm;background:var(--cinnabar);border:1px solid var(--ink);
box-shadow:2px 2px 0 var(--ink);font-size:9pt}
h2 .h2-sub{font-family:var(--sans)!important;font-size:8pt!important;letter-spacing:.05em!important;color:var(--muted)!important}

/* —— 小节题：极简索引 —— */
h3.source-sub{margin:9mm 0 3.4mm!important}
.source-sub .h3-plate,.source-sub .h3-plate.long{align-items:baseline;gap:2.4mm;padding:0 0 1.5mm!important;
border-bottom:1px solid var(--ink)!important}
.source-sub .h3-n,.source-sub .h3-plate.long .h3-n{color:var(--fox-deep)!important;
font-family:var(--sans)!important;font-size:7.6pt!important;font-weight:800!important;letter-spacing:.04em!important}
.source-sub .h3-t,.source-sub .h3-plate.long .h3-t{font-family:var(--serif)!important;font-size:13.2pt!important;
font-weight:800!important;letter-spacing:.03em!important;color:var(--ink)!important}

/* —— 盘眼：单条数据带，不再是五张小卡 —— */
.pan-essence{padding:0!important;border:1px solid var(--ink)!important;background:#fff!important}
.pe-title{margin:0!important;padding:3mm 3.6mm 2.6mm!important;border-bottom:1px solid var(--ink);
font-family:var(--serif);font-size:10.6pt;letter-spacing:.12em;color:var(--ink)!important}
.pe-title::before{background:var(--fox);width:2.2mm;height:2.2mm;transform:none}
.pe-title small{font-family:var(--sans);color:var(--muted)}
.pe-grid{gap:1px!important;background:var(--line);border:0!important}
.pe-item{background:#fff!important;border:0!important;padding:3.2mm 3.2mm 3.4mm!important;
box-shadow:none!important}
.pe-item::before{display:none}
.pe-item::after{top:2.4mm;right:2.6mm;font-family:var(--sans);font-size:6.2pt;color:var(--faint);opacity:1}
.pe-item span{border-radius:0!important;padding:.1mm 0 .1mm 1.6mm!important;background:transparent!important;
border-left:2px solid var(--pec);color:var(--pec)!important;font-family:var(--sans);font-weight:800;letter-spacing:.1em}
.pe-item b{font-family:var(--serif);font-size:8.8pt!important;font-weight:700;line-height:1.62;color:var(--ink)!important}
.pe-item:first-child{background:#fff!important;border:0!important;box-shadow:inset 3px 0 0 var(--fox)!important}
.pe-item:first-child b{font-size:9.8pt!important;color:var(--ink)!important}
.pe-item:first-child span{color:var(--fox-deep)!important;border-left-color:var(--fox)!important}

/* —— 正文模块：去掉浮起卡片，改为纸面编排 —— */
.source-p.point{padding:1mm 0 1mm 4mm!important;margin:0 0 4.4mm!important;background:transparent!important;
border:0!important;border-left:3px solid var(--lpc)!important;box-shadow:none!important}
.source-p.point .p-label{padding:0!important;background:transparent!important;color:var(--lpc)!important;
font-family:var(--sans);letter-spacing:.12em!important}
.source-p.point .p-label::before{width:1.4mm;height:1.4mm;border-radius:0!important}
.lead-p{margin:0 0 4.4mm!important;padding:1mm 0 1mm 4mm!important;background:transparent!important;
border:0!important;border-left:3px solid var(--jade-deep)!important;box-shadow:none!important}
.lead-p b{background:transparent!important;padding:0!important;color:var(--jade-deep)!important;
font-family:var(--sans);letter-spacing:.12em!important}
.lead-p b::before{width:1.4mm;height:1.4mm;border-radius:0!important}
.verdict-card{margin:3mm 0 5mm!important;border:1px solid var(--ink)!important;border-left:4px solid var(--fox)!important;
background:#fff!important;box-shadow:none!important}
.vc-head,.vc-head[data-k*="术语"]{background:#FAFAF8!important;border-bottom:1px solid var(--line)!important}
.vc-head>span{background:var(--ink)!important;color:#fff!important;font-family:var(--sans);letter-spacing:.14em!important}
.vc-body .source-p.point{padding-left:3.6mm!important}
.vc-body .source-p.point+.source-p.point{border-top:1px solid var(--line)!important}

/* —— 网格类组件：合并为连续表格，无圆角无阴影 —— */
.tb-kv{gap:1px!important;background:var(--line);border:1px solid var(--ink);padding:0!important}
.tb-kv:has(> .tb-kv-item:nth-child(4):last-child){gap:1px!important}
.tb-kv-item{border:0!important;border-top:3px solid var(--kvc)!important;background:#fff!important;
padding:3.4mm 3.4mm 3.6mm!important;box-shadow:none!important}
.tb-kv-item i{border:0;padding:.2mm 0 .2mm 1.6mm!important;border-left:2px solid var(--kvc)!important;
background:transparent!important;color:var(--kvc)!important;font-family:var(--sans);font-weight:800;letter-spacing:.1em}
.tb-kv-item::after{font-family:var(--sans);color:var(--faint);opacity:1;top:2.6mm;right:3mm}
.tb-kv-item b{font-family:var(--serif);font-size:9.8pt;font-weight:700;padding-right:4mm}
.tb-kv-note{margin-top:1.4mm;padding-top:1.4mm;border-top:1px solid var(--line)!important;font-family:var(--sans);font-size:7.4pt}

.fc-grid,.fc-grid.fc-metric{gap:1px!important;background:var(--line);border:1px solid var(--ink);margin:3mm 0 5mm!important}
.fc,.fc-metric .fc{border:0!important;border-top:3px solid var(--fcc)!important;background:#fff!important;
box-shadow:none!important}
.fc header,.fc-metric .fc header{background:#FAFAF8!important;border-bottom:1px solid var(--line)!important}
.fc-metric .fc::before{display:none}
.fc-metric .fc-body{padding:3mm 3.6mm 3.6mm}
.fc-metric .fc-f-algo{background:#FAFAF8!important;border:1px solid var(--line)!important}
.fc-metric .fc-f-score{background:var(--fcs)!important;border:1px solid var(--fcb)!important}
.fc-metric .fc-f-result{border:1px solid var(--line)!important;border-left:3px solid var(--fcc)!important}
.fc header::before{box-shadow:none!important;border-radius:0!important}
.fc header::after{font-family:var(--sans);opacity:1;color:var(--faint)}

.tb-rcs,.tb-rcs.tb-pillars{gap:1px!important;background:var(--line);border:1px solid var(--ink)}
.tb-rc,.tb-pillars .rcp,.rcp{border:0!important;border-top:3px solid var(--rcc,var(--pc))!important;
background:#fff!important;box-shadow:none!important}
.tb-rc-k,.rcp-top{background:#FAFAF8}
.rcp:nth-child(3){background:#FFF7F3!important}
.rcp-ss{border:1px solid var(--pb)!important;background:#fff!important;font-family:var(--sans)}
.rcp-char,.pn-sizhu .sz-gz .gz-c{border-radius:0!important}
figure.pan-card{border:1px solid var(--ink)!important;background:#fff!important;box-shadow:none!important}
figure.pan-card .pan-cap{background:var(--ink)!important;color:#fff!important;border-bottom:0!important;
padding:2.4mm 3.4mm!important;font-family:var(--sans);font-size:8pt;font-weight:700;letter-spacing:.16em}
figure.pan-card .pan-foot{background:#FAFAF8!important;border-top:1px solid var(--line)!important}
.pn-sizhu .sz-pillar{border:1px solid var(--line)!important;border-top:3px solid var(--pc)!important;
background:#fff!important}
.pn-sizhu .sz-pillar.day{border-color:var(--fox)!important;background:#FFF7F3!important}
.pn-sizhu .sz-k{border:1px solid var(--pb)!important;background:#fff!important;font-family:var(--sans)}
.pn-sizhu .sz-line{border-top-color:var(--line)!important}
.pn-sizhu .pan-foot span{border:0!important;border-bottom:1px solid var(--line)!important;background:transparent!important;
padding:1.2mm 0!important}
figure.pan-card .pan-foot span{border:1px solid var(--line)!important;background:#fff!important}
.pn-sizhu .pan-foot span i{border-radius:0!important;background:transparent!important;padding:0 0 0 1.4mm!important;
border-left:2px solid var(--fox)!important;font-family:var(--sans)}

.st-list,.def-list{border:1px solid var(--ink)!important;background:#fff!important}
.st-row,.st-list .st-row{border-left:3px solid var(--stc)!important;border-bottom:1px solid var(--line)!important}
.st-row.warn,.st-list .st-row.warn{border-left:3px solid var(--stc)!important;border-bottom:1px solid var(--line)!important}
.def-row{padding:2.8mm 3.6mm!important}
.def-k{background:transparent!important;padding:0!important;border-left:2px solid var(--line2);padding-left:1.8mm!important;
font-family:var(--sans);font-weight:800!important;letter-spacing:.08em!important;color:var(--ink2)!important}
.def-list.bound .def-k{border-left-color:var(--bad);color:var(--bad)!important;background:transparent!important}
.def-row:has(.def-k.dot){background:#FAFAF8!important}

.tb-vds{gap:1px!important;background:var(--line);border:1px solid var(--ink)}
.tb-vd{border:0!important;border-left:3px solid var(--vdc)!important;background:#fff!important}
.tb-vd-h{background:#FAFAF8!important}
.tb-vd-badge{box-shadow:none!important;border:1px solid var(--vdc)!important;background:#fff!important;
font-family:var(--sans);font-weight:800}

/* —— 盘面影响总表：硬朗权重图谱 —— */
.imp-list{border:1px solid var(--ink)!important;background:#fff!important}
.imp-overview{background:#FAFAF8!important;border-bottom:1px solid var(--ink)!important}
.imp-ov-kicker{font-family:var(--sans);letter-spacing:.2em;font-weight:800}
.imp-ov-kicker::before{border-radius:0!important;background:var(--fox)}
.imp-ov-total{font-family:var(--sans);font-size:6.4pt}
.imp-ov-bar{border:1px solid var(--ink);height:3mm}
.imp-ov-legend{font-family:var(--sans);font-size:6.8pt}
.imp-ov-legend span i{border-radius:0!important}
.imp-head{border-bottom:1px solid var(--ink)!important;background:#fff!important;
font-family:var(--sans);letter-spacing:.14em!important;color:var(--ink)!important}
.imp-row{padding:3.2mm 4mm 3.2mm 11mm!important;border-bottom:1px solid var(--line)!important}
.imp-row::before{font-family:var(--sans);color:var(--faint)}
.imp-row::after{width:3px;opacity:1}
.imp-h b{font-family:var(--serif);font-size:9.6pt;font-weight:800;color:var(--ink)}
.imp-h span{font-family:var(--sans);font-size:7.2pt}
.imp-b .imp-tag,.imp-tag{border-radius:0!important;font-family:var(--sans);font-size:7.8pt!important}
.imp-tag::before{border-radius:0!important}
.imp-b p,.imp-b>span:not(.imp-tag){font-size:8.8pt!important}
.imp-more{border:1px solid var(--ink)!important;background:#fff!important}
.imp-more summary{font-family:var(--sans);letter-spacing:.04em}

/* —— 尾声：硬朗落款海报 —— */
.brand-end{border-top:2px solid var(--ink)!important;padding-top:8mm!important;margin-top:15mm!important}
.brand-end::before{content:"尾声 / END";font-family:var(--sans);font-weight:800;letter-spacing:.24em;color:var(--fox-deep)}
.be-art::before{display:none}
.be-art img{max-width:46mm!important}
.be-kicker{font-family:var(--sans);font-weight:800;letter-spacing:.2em;color:var(--fox-deep)}
.be-title{font-family:var(--serif);font-size:18pt;font-weight:900;line-height:1.55;letter-spacing:-.01em}
.be-sign{font-family:var(--sans);font-size:7pt;letter-spacing:.12em;color:var(--ink2)}
.be-stamp{border:1px solid var(--ink);background:var(--cinnabar);box-shadow:2px 2px 0 var(--ink);font-size:8pt}
footer{border-top:1px solid var(--ink)!important;font-family:var(--sans);font-size:7pt;letter-spacing:.03em}

@media screen and (max-width:760px){
.brand-cover{min-height:0}
.brand-cover h1{font-size:27pt}
.brand-cover .cover-verdict .cv-v{font-size:12pt}
.bc-layout{grid-template-columns:1fr;gap:4mm}
.bc-art{order:-1;align-items:center}
.bc-art::before{width:20mm;height:20mm;left:6mm;bottom:10mm}
.bc-art::after{width:10mm;height:10mm;right:8mm;top:6mm}
.bc-art img{max-width:76mm}
.bc-art figcaption{margin-top:1mm}
.bc-seal{right:12mm;bottom:16mm;width:12mm;height:12mm;transform:rotate(-2.5deg)}
.brand-cover .kpi-row{grid-template-columns:1fr;border-bottom:1px solid var(--ink)}
.brand-cover .kpi{padding:2mm 0!important;border-left:0!important;border-top:1px solid var(--line2)!important}
.brand-cover .kpi:first-child{border-top:0!important}
h2::after{width:12mm!important;height:12mm!important;font-size:10.5pt!important;top:5mm!important}
h2 .h2-t{font-size:18pt!important;padding-right:16mm}
.pe-grid{gap:1px!important}
.imp-ov-main{gap:1.4mm}
.imp-head{display:none}
}
/* ===== 品牌视觉 6.0：艺术书封面 · 海报大字 · 全直角 ===== */
.bc-masthead{border-bottom:3px solid var(--ink);padding-bottom:3mm}
.bc-logo .logo-word .bw{font-size:15.5pt;letter-spacing:.14em;font-weight:900}
.bc-imprint{gap:2mm}
.bc-imprint span{background:var(--ink);color:#fff;padding:1.3mm 2.8mm 1.1mm;font-size:6.4pt;letter-spacing:.18em}
.bc-imprint i{color:var(--fox-deep);font-size:6.8pt;letter-spacing:.14em}
.bc-layout{grid-template-columns:minmax(0,1.18fr) minmax(0,.82fr);gap:4mm;margin-top:3mm;align-items:center}
.bc-copy{padding:0}
.brand-cover .ck{display:inline-block;padding:1.2mm 3mm 1.1mm;background:var(--fox);color:#fff;
font-family:var(--sans);font-size:6.6pt;font-weight:900;letter-spacing:.32em}
.brand-cover h1{margin:4.8mm 0 0;font-family:var(--serif);font-size:44pt;font-weight:900;
line-height:1.04;letter-spacing:-.03em;color:var(--ink)}
.brand-cover .rule{width:100%;height:3px;margin:5mm 0 4.4mm;
background:linear-gradient(90deg,var(--ink) 0 76%,var(--fox) 76% 100%);clip-path:none}
.brand-cover .sub{font-family:var(--sans);font-size:8.6pt;font-weight:700;letter-spacing:.08em;color:var(--ink2)}
.brand-cover .stand{max-width:98mm;margin:4.2mm 0 0;padding:2.4mm 0 0;border-top:1px solid var(--ink);
font-family:var(--serif);font-size:9.4pt;line-height:1.95;color:var(--ink2)}
.brand-cover .stand i{background:var(--ink);color:#fff;font-family:var(--sans);font-size:6pt;font-weight:800;
letter-spacing:.18em;padding:.5mm 1.8mm;margin-right:2.4mm}
.brand-cover .cover-verdict{max-width:104mm;margin:5.4mm 0 0;padding:4.2mm 4.6mm 4.6mm;
background:var(--ink);border:0;border-top:4px solid var(--fox)}
.brand-cover .cover-verdict .cv-l{display:inline-flex;align-items:center;gap:2mm;color:var(--fox);
font-family:var(--sans);font-size:6.2pt;font-weight:900;letter-spacing:.26em}
.brand-cover .cover-verdict .cv-l::before{content:"";width:1.8mm;height:1.8mm;background:var(--fox)}
.brand-cover .cover-verdict .cv-v{margin-top:2.2mm;color:#fff;font-family:var(--serif);
font-size:12.8pt;font-weight:700;line-height:1.82;letter-spacing:.01em}
.bc-art{align-items:center;justify-content:center}
.bc-art::before{left:0;bottom:10mm;width:30mm;height:30mm;background:var(--jade)}
.bc-art::after{right:2mm;top:2mm;width:14mm;height:14mm;border:2px solid var(--fox)}
.bc-art img{max-width:100mm}
.bc-art figcaption{align-self:center;margin-top:2mm}
.bc-seal{right:0;bottom:12mm;width:15mm;height:15mm;border:2px solid var(--ink);background:var(--cinnabar);
box-shadow:3px 3px 0 var(--ink)!important;transform:rotate(-2deg)}
.brand-cover .kpis{margin-top:0}
.brand-cover .kpi-row{background:var(--ink);border:0;padding:3.2mm 4mm 3.4mm;color:#fff}
.brand-cover .kpi{border-left:1px solid #4B4640!important;padding:0 4.4mm!important}
.brand-cover .kpi:first-child{padding-left:0!important;border-left:0!important}
.brand-cover .kpi .l{color:var(--fox)!important;font-size:6.1pt;letter-spacing:.2em}
.brand-cover .kpi .l::before{background:var(--fox)}
.brand-cover .kpi .v{color:#fff!important;font-size:10.8pt;font-weight:800}
.brand-cover .kpi .s{color:#B9B4AC!important;font-size:6pt}
.bc-colophon{border-top:0;background:var(--ink);padding:2.2mm 4mm 2.4mm;color:#9C968E;
font-family:var(--sans);font-size:5.8pt;letter-spacing:.16em;margin-top:0}

/* —— 章题：海报式大号章序 —— */
h2{position:relative!important;display:grid!important;grid-template-columns:minmax(0,1fr) auto!important;
grid-template-rows:auto auto auto!important;align-items:end!important;column-gap:6mm!important;
min-height:26mm;margin:14mm 0 7mm!important;padding:6mm 0 4mm!important;
border-top:4px solid var(--ink)!important;border-bottom:1px solid var(--ink)!important;overflow:visible!important}
h2::before{grid-column:1!important;grid-row:1!important;content:"第 " counter(sec,cjk-ideographic) " 章"!important;
display:block!important;margin:0 0 2mm!important;padding:0!important;font-family:var(--sans)!important;
font-size:6.4pt!important;font-weight:900!important;letter-spacing:.32em!important;color:var(--fox-deep)!important;line-height:1!important}
h2::after{content:counter(sec,decimal-leading-zero)!important;position:static!important;right:auto!important;top:auto!important;
grid-column:2!important;grid-row:1 / span 2!important;display:flex!important;align-items:center;justify-content:center;
width:22mm!important;height:22mm!important;margin:0!important;padding:0!important;background:var(--fox)!important;
color:#fff!important;border:2px solid var(--ink)!important;box-shadow:4px 4px 0 var(--ink)!important;
font-family:var(--sans)!important;font-size:23pt!important;font-weight:900!important;letter-spacing:-.02em!important;
line-height:1!important;opacity:1!important;z-index:2!important}
h2 .h2-t{grid-column:1!important;grid-row:2!important;padding-right:0!important;font-family:var(--serif);
font-size:24pt;font-weight:900;letter-spacing:.02em;line-height:1.25}
h2 .h2-t::before{width:7.2mm;height:7.2mm;margin-right:3mm;background:var(--cinnabar);
border:1px solid var(--ink);box-shadow:2px 2px 0 var(--ink);font-size:9.4pt}
h2 .h2-sub{grid-column:1 / span 2!important;grid-row:3!important;margin-top:2.2mm!important;
font-family:var(--sans)!important;font-size:7.6pt!important;letter-spacing:.05em!important;color:var(--muted)!important}
h3.source-sub{margin:8.5mm 0 3.2mm!important}
.source-sub .h3-plate,.source-sub .h3-plate.long{border-bottom:2px solid var(--ink)!important;padding-bottom:1.4mm!important}
.source-sub .h3-n,.source-sub .h3-plate.long .h3-n{font-family:var(--sans)!important;font-size:7.4pt!important;
font-weight:900!important;color:var(--fox-deep)!important}
.source-sub .h3-t,.source-sub .h3-plate.long .h3-t{font-family:var(--serif)!important;font-size:14pt!important;
font-weight:900!important;letter-spacing:.02em!important}

/* —— 组件精修：纯平、无阴影、无圆角 —— */
.rcp-char,.pn-sizhu .sz-gz .gz-c{box-shadow:none!important;border:1px solid var(--wxb,var(--line2))!important}
.rcp-char{background:var(--wxs,var(--paper-deep))!important}
.pn-sizhu .sz-gz .gz-c{background:var(--wxs,var(--paper-deep))!important}
.pe-item::after{color:var(--faint)!important;opacity:1!important;font-family:var(--sans)}
.tb-kv-item::after,.fc header::after,.tb-rc-k::after{font-family:var(--sans);color:var(--faint);opacity:1}
.pn-sizhu .pan-foot span{border-bottom:1px solid var(--line)!important}
.pan-card .pan-cap{font-weight:800!important}

@media screen and (max-width:760px){
.bc-layout{grid-template-columns:1fr!important;gap:5mm!important}
.bc-copy{padding:0!important}
.brand-cover .ck{padding:1mm 2.4mm;font-size:6pt}
.brand-cover h1{font-size:29pt;line-height:1.08}
.brand-cover .cover-verdict{padding:3.4mm 3.6mm 3.8mm;margin-top:4.4mm}
.brand-cover .cover-verdict .cv-v{font-size:11.6pt}
.bc-art::before{width:24mm;height:24mm;left:2mm;bottom:8mm}
.bc-art::after{width:10mm;height:10mm;right:4mm;top:2mm}
.bc-art img{max-width:80mm}
.bc-seal{right:8mm;bottom:14mm;width:12mm;height:12mm;border-width:1.5px;box-shadow:2px 2px 0 var(--ink)!important}
.brand-cover .kpi-row{padding:2.6mm 3mm 3mm}
.brand-cover .kpi{padding:1.8mm 0!important;border-left:0!important;border-top:1px solid #4B4640!important}
.brand-cover .kpi:first-child{border-top:0!important}
.bc-colophon{padding:2mm 3mm;flex-direction:column;gap:.8mm}
h2{grid-template-columns:minmax(0,1fr) auto!important;column-gap:4mm!important;padding:5mm 0 3.4mm!important;margin:12mm 0 5.5mm!important}
h2::after{width:16mm!important;height:16mm!important;font-size:16pt!important;box-shadow:3px 3px 0 var(--ink)!important}
h2 .h2-t{font-size:18pt!important}
.source-sub .h3-t,.source-sub .h3-plate.long .h3-t{font-size:11.4pt!important}
}
/* ===== 品牌视觉 7.0：减黑增白 · 去掉多余黄框 · 修复五卡网格缺失 ===== */
.page{border-top-width:2px}
.bc-imprint span{background:transparent;color:var(--ink);border:1px solid var(--ink);padding:1.1mm 2.4mm 1mm}
.brand-cover .stand i{background:transparent;color:var(--fox-deep);padding:0 0 0 1.8mm;border-left:2px solid var(--fox)}
.bc-art::after{display:none!important}
.bc-art::before{width:26mm;height:26mm;left:0;bottom:12mm}

/* 减黑：结论块改浅色纸卡，KPI/页脚改白底细线 */
.brand-cover .cover-verdict{max-width:104mm;margin:5.4mm 0 0;padding:3.8mm 4.2mm 4mm;
background:#FAFAF8;border:1px solid var(--line2);border-left:4px solid var(--fox);border-top:0}
.brand-cover .cover-verdict .cv-l{color:var(--fox-deep);font-size:6.2pt;letter-spacing:.24em}
.brand-cover .cover-verdict .cv-l::before{background:var(--fox)}
.brand-cover .cover-verdict .cv-v{margin-top:2mm;color:var(--ink);font-size:12.6pt;font-weight:700;line-height:1.82}
.brand-cover .kpi-row{background:#fff;border-top:2px solid var(--ink);border-bottom:1px solid var(--line2);
padding:3mm 0 3.4mm;color:var(--ink)}
.brand-cover .kpi{border-left:1px solid var(--line2)!important}
.brand-cover .kpi .l{color:var(--fox-deep)!important}
.brand-cover .kpi .v{color:var(--ink)!important}
.brand-cover .kpi .s{color:var(--muted)!important}
.bc-colophon{border-top:1px solid var(--line2);background:#fff;color:var(--muted);padding:2.2mm 0 0}
.bc-seal{box-shadow:2px 2px 0 var(--jade)!important}
h2{border-top-width:3px!important}
h2::after{box-shadow:3px 3px 0 var(--jade)!important}

/* 盘面卡标题：去掉整条黑底，改白底 + 橙方点 */
figure.pan-card .pan-cap{display:flex!important;align-items:center;gap:2.2mm;background:#fff!important;
color:var(--ink)!important;border-bottom:2px solid var(--ink)!important;padding:2.6mm 3.4mm!important;
font-family:var(--sans)!important;font-size:8.2pt!important;font-weight:800!important;letter-spacing:.12em}
figure.pan-card .pan-cap::before{content:"";width:2.2mm;height:2.2mm;background:var(--fox);display:inline-block}
.verdict-card .vc-head>span,.vc-head>span{background:var(--fox)!important;color:#fff!important}

/* 字段卡网格：改弹性网格，末行自动撑满，不再留下灰色空格 */
.fc-grid,.fc-grid.fc-metric{display:flex!important;flex-wrap:wrap;align-items:stretch;
gap:1px!important;background:transparent!important;border:0!important;margin:3mm 0 5mm!important}
.fc-grid>.fc,.fc-grid.fc-metric>.fc{flex:1 1 calc(33.333% - 1px);min-width:56mm;
box-shadow:0 0 0 1px var(--line)!important;border-top:3px solid var(--fcc)!important}
.fc-grid.fc-metric>.fc{flex:1 1 70mm;min-width:68mm}
.fc header{background:#FAFAF8!important;border-bottom:1px solid var(--line)!important}
.bc-art img{max-width:100mm}
@media screen and (max-width:760px){
.fc-grid>.fc,.fc-grid.fc-metric>.fc{flex:1 1 100%!important;min-width:0}
.bc-seal{box-shadow:2px 2px 0 var(--jade)!important}
h2::after{box-shadow:2px 2px 0 var(--jade)!important}
}

/* ===== 品牌视觉 8.0：封面去掉青绿色块，只留灵狐本体 ===== */
.bc-art::before{display:none!important}
/* ===== 品牌视觉 9.0：彻底清除网格留白灰洞 ===== */
/* 不再用容器底色画网格线；网格线由子项外描边形成，末行不满也不会露灰洞 */
.pe-grid{gap:1px!important;background:transparent!important}
.pe-item{box-shadow:0 0 0 1px var(--line)!important}
.pe-item:first-child{box-shadow:inset 3px 0 0 var(--fox),0 0 0 1px var(--line)!important}
.tb-kv{gap:1px!important;background:transparent!important}
.tb-kv-item{box-shadow:0 0 0 1px var(--line)!important}
.tb-rcs,.tb-rcs.tb-pillars{gap:1px!important;background:transparent!important}
.tb-rc,.tb-rcs.tb-pillars .rcp,.rcp{box-shadow:0 0 0 1px var(--line)!important}
.tb-vds{gap:1px!important;background:transparent!important}
.tb-vd{box-shadow:0 0 0 1px var(--line)!important}
.fc-grid,.fc-grid.fc-metric{gap:1px!important;background:transparent!important}
.fc-grid>.fc,.fc-grid.fc-metric>.fc{box-shadow:0 0 0 1px var(--line)!important}
@media screen and (max-width:760px){
.pe-grid:has(> .pe-item:nth-child(5):last-child)>.pe-item:nth-child(5){grid-column:1/-1}
}
/* ===== 品牌视觉 10.0：流年记录改为「三栏编年史」，而不是三张白卡 ===== */
.tb-rcs.tb-rcs-years{
display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
gap:0!important;background:#fff!important;border:0!important;
border-top:3px solid var(--ink)!important;border-bottom:1px solid var(--ink)!important;
box-shadow:none!important;counter-reset:yrc}
.tb-rcs.tb-rcs-years .tb-rc{
--acc:var(--jade-deep);
display:flex!important;flex-direction:column;gap:0!important;min-width:0;
padding:0!important;background:#fff!important;border:0!important;
border-right:1px solid var(--line2)!important;box-shadow:none!important;counter-increment:yrc}
.tb-rcs.tb-rcs-years .tb-rc:nth-child(1){--acc:var(--jade-deep)}
.tb-rcs.tb-rcs-years .tb-rc:nth-child(2){--acc:var(--fox-deep)}
.tb-rcs.tb-rcs-years .tb-rc:nth-child(3){--acc:#8A6A1F}
.tb-rcs.tb-rcs-years .tb-rc:last-child{border-right:0!important}
.tb-rcs.tb-rcs-years .tb-rc-k{
position:relative!important;display:block!important;margin:0!important;
padding:4.6mm 4.6mm 3.4mm!important;border:0!important;border-top:4px solid var(--acc)!important;
background:transparent!important;font-family:var(--serif)!important;
font-size:24pt!important;font-weight:900!important;line-height:1!important;
letter-spacing:-.02em!important;color:var(--ink)!important}
.tb-rcs.tb-rcs-years .tb-rc-k::before{
content:"流年";display:block;margin-bottom:2.2mm;font-family:var(--sans);
font-size:6.2pt;font-weight:800;letter-spacing:.3em;line-height:1;color:var(--acc)}
.tb-rcs.tb-rcs-years .tb-rc-k::after{
content:counter(yrc,decimal-leading-zero);position:absolute;right:4.6mm;top:4.8mm;
font-family:var(--sans);font-size:6.4pt;font-weight:700;letter-spacing:.04em;color:var(--faint)}
.tb-rcs.tb-rcs-years .tb-rc-body{
display:flex!important;flex-direction:column;gap:0!important;
padding:0 4.6mm 4.6mm!important;border:0!important}
.tb-rcs.tb-rcs-years .tb-rc-body>span{
display:grid!important;grid-template-columns:13mm minmax(0,1fr)!important;gap:2.4mm!important;
align-items:baseline;min-width:0;padding:2mm 0!important;border:0!important;
border-bottom:1px solid var(--line)!important;border-radius:0!important;background:transparent!important;
font-size:8.4pt!important;line-height:1.7!important;color:var(--ink2)}
.tb-rcs.tb-rcs-years .tb-rc-body>span i{
font-size:6.4pt!important;font-weight:700!important;letter-spacing:.08em!important;
color:var(--muted)!important;white-space:nowrap}
.tb-rcs.tb-rcs-years .tb-rc-body>span:nth-child(1){
font-family:var(--serif);font-size:10pt!important;font-weight:700;color:var(--ink)}
.tb-rcs.tb-rcs-years .tb-rc-body>span:nth-child(2){
font-family:var(--serif);font-size:11pt!important;font-weight:900;color:var(--acc)}
.tb-rcs.tb-rcs-years .tb-rc-body>span:nth-child(4){
font-weight:700;color:var(--acc)}
.tb-rcs.tb-rcs-years .tb-rc-body>span:last-child{
display:block!important;margin-top:3mm;padding:3mm 0 0 3.4mm!important;
border:0!important;border-left:3px solid var(--acc)!important;
font-family:var(--serif);font-size:8.6pt!important;line-height:1.9!important;color:var(--ink2)}
.tb-rcs.tb-rcs-years .tb-rc-body>span:last-child i{
display:block;margin-bottom:1.4mm;color:var(--acc);font-size:6.2pt}
@media screen and (max-width:760px){
.tb-rcs.tb-rcs-years{grid-template-columns:1fr!important}
.tb-rcs.tb-rcs-years .tb-rc{
border-right:0!important;border-bottom:1px solid var(--line2)!important}
.tb-rcs.tb-rcs-years .tb-rc:last-child{border-bottom:0!important}
.tb-rcs.tb-rcs-years .tb-rc-k{font-size:21pt!important;padding:4mm 4mm 3mm!important}
.tb-rcs.tb-rcs-years .tb-rc-body{padding:0 4mm 4mm!important}
}
/* ===== 品牌视觉 11.0：全站网格末行自动补齐，不再留下半格空白 ===== */
.pe-grid{display:flex!important;flex-wrap:wrap;gap:1px!important;background:transparent!important}
.pe-item{flex:1 1 28mm;min-width:28mm}

.tb-kv{display:flex!important;flex-wrap:wrap;gap:1px!important;background:transparent!important}
.tb-kv-item{flex:1 1 calc(33.333% - 1px);min-width:52mm}

.tb-rcs:not(.tb-rcs-years):not(.tb-pillars){
display:flex!important;flex-wrap:wrap;gap:1px!important;background:transparent!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars)>.tb-rc{flex:1 1 calc(50% - 1px);min-width:0}

@media screen and (max-width:760px){
.pe-item{flex:1 1 calc(50% - 1px);min-width:0}
.tb-kv-item{flex:1 1 100%;min-width:0}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars)>.tb-rc{flex:1 1 100%}
}
"""

# 旧版小头像仅在独立分发、工作区品牌主标不可用时兜底。
_MASCOT_FALLBACK_B64 = "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAYEBAUEBAYFBQUGBgYHCQ4JCQgICRINDQoOFRIWFhUSFBQXGiEcFxgfGRQUHScdHyIjJSUlFhwpLCgkKyEkJST/2wBDAQYGBgkICREJCREkGBQYJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCT/wAARCADwAPADASIAAhEBAxEB/8QAHQAAAAcBAQEAAAAAAAAAAAAABwAFAQYCBAMICf/EAEgQAAEDAwMCBAIHBQUFBgcAAAECAwQRBQAGIRIxQQdRYRMicYEUMqGRQlIIIxWxYsEzciTR8BaCNEMXJeGSwvE1RWNzg6Ky/8QAGwEAAQUBAQAAAAAAAAAAAAAABgABAwIEBQf/xAA0EQABAwIEBAQEBwADAQAAAAABAAIDEQQFMSFBElHwYbHRgXETIsGRMuEGFKHxIzNCUsL/2gAMAwEAAhEDEQA/APVFcOHDiSRxsfOEuS3DjrfdNEoH4nyxJJpkxiC17jy+I6ADqo+QGYedzuHxJIgMnpUcnFD+QwwYrkp0T5qaun+7bPRpPb6cU6Y6ZJqNPxFfFILshR6qdcJx12GAU0QyWldlNLUkj6a5H9R+L2idLTzbbhfmFXEEj6lEQuS/XyKGwog+hpjaU8WNK6xnqt0CXIYm0Km40+MuK4+kbFTaXACsA1BpuKdMZJKzse+Wz95EkC4tDcsv7OU9Fd872nU8K6OGOeUaWnZUd4cVV9PPFXriZeNPQr02A+gpeT9h5vZaPp74kkrVw5EhcbxpYhFzCrjbwaCUgfvGx/UP9fxySwZse4R0yYryHWldFJP3eh9MSS0YcauPiTo4cOHEkjhw4cSSOHDhxJI4ThxsSSOVW4htBWtQSlO5JNAMyzrk3EUGUpU/IX9hlHU+p8h65latr0xYeuawum6Y6P7tHz/UcSZWVdH5aii2sc09C+5sgfLucsmz+/Rc+Q7JV+mvFA+gYohIAAAAAFAB2zHdLxbrFBduF0nRoMRkVcfkOBCE/MnbHSXVuBFZ/u47SfkkZ19tA24p+VMAa/8A7T0m5zzB8N9JydRIRyCp8gKZYJH6RQEj1JT6DGZ8ffENxrirwoHvV3UbshKKV36prXIX3ETDR7gPUKZltK8VY0n0KHORbYckUdjNK9eND+IzK4zNtyC5EKpbSRvGdV8dP6FH+R/HINofxvg6p1P/ALr3WxXLTt3cbLsVmYUrRKSkVVwWnaoAJp6de2CZWvTJGuDhxNNQo3NLTwuFCrYcbHx0yOJEz/P3VqKd2Y6fdcHmrsMVlEJSVKNABU4lWRKnUPzV/akuFQ9EjYY4TFKQ23wLfEXVF2u10d0zZZLsKAwpDNzmsGj7jjieSYzJ/KQgha1jcBSQKE1AmzJTUKK9KeWhtpltTi1LNEpSkVJJ7DbPOGgNQxb/AKWZu0d592UtTipTjjakc5jiubziSftD4ggEdAkAdMwYlcOggLm55ey6OFWrbi4DH5Z+/brZSGwKa0gt9vTrEOIFVSp5uKgOOjsVLpyJ77k9c23W5t6qifw/VUCNdofLmnmng4yrsptxNFIUPMGuWf8AD7UN3tiXLVfYlqUpoLaWuL9Y9xVQRWpHFFKg0BO9R6oUaZNjTDZr/BFtvTTfuKZSvmzIbrT3WF/mRXqD8SehHfBh376Jgm4jTlXL3B2RQDh80ht+EV50pX2I3TQ9W638OprDrd2kax0wyr2nITscfX47HULS4N3lJ6UO5AHzA36Z1RadX2WNebLMRMgyE1Q4nahHVKgd0qB2IO4wHVTBb3G5KW+QQtJ4kVr54iPW24W+/O6i0hc0Wi7OKK3m6ExJ4O/F1seY/OPiHrtnQscdqeG4+4+q59/+nyBx23LI/RekFICwQQCCKEHvkam6elWiSq46eUG1E1dhk/u3R6eR/wBhgb+F/jzcblqaPorW9vREvUgqEeSwni26oAq4lNSKEBXFaTQ0oQk7YN1QrCRrg4cTTohhzS0lrhQpMsmoot6SpKApmS3s7Hc2Wg/2j1xVriDf9NpuS0zYbpiXFrdD6duXor/XOVj1MtyR/C7w2ItxQab7Jd9R6n7+3lllVSMYa4wOOMSSfDhw4ydHDhrhxJInEyVcHZDyodv4lxOzjx3S1/qfTGkyHri6qJCWUNpNHpA/L/Sn+r+WbIsRmGwllhAQhP3+p8ziTLlBt7MFJ4VW4vdbq91LPqc1E0GJmotS2fSdqeu17uDECCwKreeVQegA6knsBUnAHvGtNa+JE2VLYnTNHaK9pSGeNG5s1Pdwk7tJI79h0rucinnjgbxyGgU0FvJM7gjFSptrvxvRbbjI0xom3K1HqRo8HgmoiQD3U8502/SD2NSOmBc/4fTtaTjdfEW+Sb/LV9iGytTUOMPJCRTp5inrXFTTjTjsdqPpuC3Z9MMqHKa80PcuBHZpJoSFUqXV7nsO+K2ob+xammGY8dcq4Sj7UC3s7uynf0p/mVHZI3ODt7iVxI8RQ6V5Z/l1VEdlhtvE0yz6032/NXJsml7OjmuNb7dFRxSkkNttgfPv95xQtTcK52abfHZa7fbILRedekxHWqICeXIBSQVJp3FcWtEeG/1H/vjVbcC5312i0j2ubNvFB+6Z5EjY1JXQFRPWgAyfKo4hSV/GlQIIVuCPXGhwpg1mNTv1mVWfGJPwwCg2/rILz3rS0Sb5Zmp1lk+1eLcpM62S2VCocAqAk9CFDbyNRk4/Zv8AEy4+IGlH41+kB+821wJccIAU8yuvBagKfEClaDsN05Ho9sTpy8XqxMsqYjwpq1RG6USmM6A42Ef0AqWkeXAjtkS8Peegv2hYcVgrbg6lQ8KD7FClSymnYpdRUeizk+ETGKZ9o45ajr7H7qPF4RNCy9aM9D19wvVvfHxhj4QodSfenlIhlls/vJBDSfp65pYYTHZQyn7KEhOYX/8AMX1pH5Y7XM/4iaDFLtjpkEv7RuonY+kY2krY+kXrU8lEGOzyoVNch7iifyoGwJ8iRiFpjT8aCzadNwVByPEQhj3QP7wg8nHP+JXI/TmPWq06j8dZ0oth2NpW1txUKrQIlP1VX1PBR+VPlkw0FEQ5cnXjUqaRQbeZA/swcxWX4twy1GVanr2RLhMXwLaS8OdKDr3QgNsoabShCQhCQAABQAemIWr9FWzWMNlmeHW3oznvxJbBCXorg/Mg+vQg1ChsRkhPTG6ihzaQuTVAkluW3InWi6BpNwgOBLvA8Q+0RVEhCeoQrof0qCk+VaJCmB7KyQlNOJG9U1/s339cEnWuhomq4iHW1IhXmICqDcAiqmVHqlQ/O0ropB2I8iAcCqyTpkxEuBdWW4d7tb31acwhXJKVgVStPcoWkhQJ9fLB7EcPEQ+LGPl37Hy65IrwjE/jf4yn5hl3Hn/a73XS0PUQaclyXoUuCr6xDuMUJ9+K7WqVoHcVA5J6H8DkttfinddIGMz4kLtYgS0n6nqG2Bf1V1aRUtOtqHJtw027KOwodsjDRKaJI+JChtt38vTFRTsC4Q3rbdIocssvkkx1D3Q1sPiAPU17H/TJMMxQ24+G/wDD1/HXNUxbCBOfiM/F4/n/AFyQw2u6wL5bo9ytktmZDkoC2n2VBSFpPcEZkv8Ap+PfYvBdEPoH7p4DdJ8vlnnHTmoZP7O2rFsyi5I0De3QoKZ+MW949FAfpI6jqQPNO/qBiQ1KZbfYcQ604kLQtBqlaSKgg9wRhdDK2Vge3JBs0Lonljswovp3UMmLLNlvVUyEHi26o/b8gT3r2PfJb1zBOs8G5OIclRkOrQKBRqDT6M4DTcBP9177J823lD+3JVElbHxK/hMln/l7tNT6OcXB94x+F6aGz0OQP60KQfu2xkkp0xKkyXbk8uHEWUMINH30/wD8J9fM9sZxy6SqRlxxFSs/G8hznRPkPInFCOw1GZSyygIQgUAGJJPHZbjMpaaQEISKADI9r/xAsnhzYHLze31BFfbYjtDk9JcPRDae5+4dTid4neK1g8MbWp64PpfuTqKw7Yyqr8pRISKDsKncnyNKnbActtgut9vLer9dSUzr+pFWIyf+WtSDuG2k7jn5q3ofM1OZL29jtY+N/oOa2WVlJdScDPU8l1jW69eIuoGtY69Qy3HjFS7XYlK5Mw0gV5OD87p2+nbyAWZdob1HI96fKebtDfEvMUT/AJhzrxPc79q023rm330utBtSQlI6gdaeQ8s5TJqOBdkLbjRmUlRJ2Q0gCpV9AFTgfPeyTycbs9h5dVRnb2DLdhY0UG56/oLDqnVkezxEPOMLcccUI9vtrG7shw7JbQOpJJFTTb8Ml/hjoKXZlu6m1Lwd1JOb4FCTVu2sk1Edv/1K7n0G6F4UaPdvt7X4iXuOAFtlmwxnEgliKd/rB8nHK1HcJPqKC7Smd2ztBA2rvxnPt2H1Q7f3xuHcLNGDLv3KY9gNq44Nant2yvX07/IY4PfzzRusKCrVTPHX16dUslS4cBaU9gj9+mv/AJkn8cD3xOanoRp642qV/DpsS6ISi4hCSYocSUAknokqKQe2+CRrWP7XiG44XXFfXNP1DZpxSWZaOm3k8rrXr2yPags7F/sU61yGvdRJZUgJrT4qVSa9qKAP0Zxrp4t75kvOlfAoismfucOfFyrTxC9CY+GmMTTC9B6S7b++mT5PYu+0n5JGaLnPRa7dKnuJKkRmVvKSD1CUlRH3ZwsFDbUr7rWtf/7HIZ4+6uGjPC+8TS0p1UttUBIQriUqeQpIUD6dfoxJlC45tl1fVqq3iQF6kZjyXg+EghLSVAGo6hVa77045L/DsVcmq2qeH9uRKNFNvstuirU17zNritqS2KJBLaapA7UAGS/w6BrMUfJA/mcDYpTNiHGe/hRGj4mxYXwjkP5NVOK7Y3fCMOd8hDCJ3wN/FvQ0u6ojas03HSrUNpBJZR8JuUb88dR7qoKor0O3fBHr549MVARQjQpwS0gtNCEBdkvFv1HbGLrAUXY7wI4r+FaSNilQ7KB6jN8dwtngeqkrAJApQpp+IxJ1/aP+zDXKr00j29LaldCZHAfBAnn85HZDnc+dfIYpNrbksocacQ42TyQtCgpJ7VBGxwRv7Q20tB+E5HrkjbD71t3D8x+YZj6ql0gx5ttetc1luVDdSA42oAhSSQSadj/IjMek9WyvBC7RrPdZ8i4eHk6ibfPeHJy0uE/3bnf261Hpsdt82yrjCiOxo8mVHadkucY6FkBTiqbpT3PnmDUF2tUWE5a7lGcuImJPG3sM+668OhonsP6iQB55owy+lt30AqDt5ef3WfE7GK5ZUmjhv79ZIatR62tGmdKP6pfeVLtjKELC4QDxdC1BKeFDQ1KgK1piNH8QL+qintDTS3xKiYt0hulPpQrT8Xp/PAC0Xf8AV/hhbk6NuUOySLJe3imG3dnluRoBWVVYcUhJ3XVP9Na77nJtEvOpTIVFutkskVqpAftsgrSmgoAUrSFfgThNdYmyJoewgg90MWmFvmeY31B9vH6ISo/jLogvtw7jfWLNcFL9tUC6/wCWkNK8lJVsAaiiqlJ7E5NG3m320utLS42sVStJqFD0PfANfLM+P9WnwoNwYCePszYyH0hPkOQJA+RGR8aVl2V1UjRF/uekiVcvq0d5T8M+f7lwkD6DtkEWPW7h89QfutM36euWH5KOHvTxXpXY5FvEnXtu8N9KS77P/erQOEaKlVFyXjsltPfc9SOgqcBqHrXxmsc1uTIuFj1HCjFSFRFNCM5MQfzlQTRCx2pt1rXI1e9Z3rVOv06hv2iNSPtRWkN26CA2tqASAVrSqoStaqA1NCOnYHNpxGExl8bg6m1R9aLCMNnDw2RpA50P0qu2ldIX2dqyZrfXvsyL3KIcYiBfJEKqRxPUgKSnZKanjvXfpPW+CVkqTyoDQeuckO80lzitPMV4r6pr2PrnQlJrSg2pgPeXUlzIXv8AtyRvaWcdtEI2ep5rlSpr0xKulokayvNs0awFCNcOUm6PJO7cJpSeSR6uKKUD6cWEI5EJTWpxY8GLQqVAna1lAfWL6vjFTWoagtqUGkjbqo81n/EPLNmEW/xJviHJvjt5rHjVz8KH4Yzdp6boRmWWozSGWW0NNoSEoQgUCUgUAHoBtl+2GtcIwoQimAFd8ciu+E4cYBKqDXxLiup1hpiWlQCHItxiqFPtHg26N/8A8R/DEgGhr5ZJfFt1thnTT6jRabwGk+ZDkZ9JH9v0ZHVo4OUqD3BGD2NgCRp7fVFGAO/ye08/ohyzm+ShlxXkkn7s6ZxlbxXv8Cv5YZoLWKwp42eJ6tg/jgV/tYJSvwgk8muYE6LVX6PjpX+z6cFaxKBs8T/7QGB3+01bmp/gxf3FqWlUT2ZLZR+tLqQPooo4tkgo0+FNrKXAoLSlKTyNSaJAFfoyZeHS+QmGp24CnYbHISZBkttyVEqL7SFknzKQcW9D3xu36ij2t0L5XJDgbP5eTaedD6lPKnyOAtj8t2B3P1XoGJDisSew+iFDDhAGOdxSnTCZBiqRQ1ywG1cj+ste6f0JARLvk32i8rgxHbSXH5KuyW2xuo/cO5wPZOude6peKILDWjbaoiinkJlXNaf8B/dsn/FUjE57Y28TzQKzGPkPDGKlCTqyHYLtZXrLqN2IiFdB9V9uQ6lv3lHcBFTuoEAincDAH0Rou/aAmXKyz50W4W33VOxn2nCVJXyIIKT05J4qNNgqozYvQFjXfl3u4LuN+nEJCXLzJ+s+2ofnCaAA7eVBTYZIk9amp884eJ4kySMwxag5k/REWF4VJE/48uh2A+qTBpy3C+uX0xyu4LbDSXXFFXtIApxQDskHvTrU4pcByJ4gKIpypvTyrlkqKab5Ynl9oA1OcFz3OzPZd8NDfwhZr7aYN/bejz2GZsUhBUh1I4qIApt6EZ2DIQoNqATxomnYY/CqqE0Hr2yyaOJ4dONVFR77YznuIpXRMGhmSqluqqVA67k7YxUunEk0HQZ0WhVVFZAPEK/HOaapUCagV3I60xq1Vwa6ouAEjagIqPUZSgrSmGUmiyhKhQHrWuw/nhr17HLAJ2nQJ09/LH4fFsa5VI2zoE1ClE9BX5nHTHRcZURidHdiSTJSw8gocMZ32naEb8VflPrmG3eMGs9I2tu2TvDUTGoSQyw5ZZYW37KU0SnhuqoAAr09MVOPwlWMAAa9/PN1niTrVpaGgglc2+wxl0Q4uIISnon9oHSOq3xAuC3tNXflx+oXX92T5cVkBJ+RofTBOJpgLXe3Qb8wY94gxbk0pPHjLbDhSP6Sd0n1BBxPtzerdGMkaNvn1qI2pJFivay62Ug7oYkH4m6jYBW3eud63xSCc8J+U98vv5oeucHuIBxD5h2z+yHnrhyG6G8T7TrSXItJjzLRf4aeUq0z0cHmhWnJJ6OJ/qT2INBXJnTOiWkZrlggoNfHhEs6bsjkAf5lF+hlBKQoJB5hRPpxJxGUaUI6Z0/aB1gjTq9KQae6uVcFPfV0minuKQhKR5fE6DU/pwgKRxWpHJsEp9D6YO42DxsqNKHxRPgJHw30Otfohyyi08klPmCMvXDhkgxJOnFE2lofoKkfgo5F/HZhUjwf1ahHUW5xfQnZNFHp6DJVZKIblsj/AKclY/E1zpe2Ycmzz2bg4huE5HcRIW4oJSlopIUST0AFTj7JBAXDluXC02qWun+YgR3U0AHwlpNNu3TEvVVye07Dh6lYFXLHNYnKT3W0FcHU/S2tWd9L2K66d0nZoV3U0t5EdSGXG18g4wlxQaXX1QEkehGKDjLcplxh9CXGnUlC0K6KSRQg/RgBM4214XHZ3X8FejwtFzYNb/6b14Ia48lmXHakxnA6w8hLja09FoIqD9IIwOfFLxPuGnJjGmNKQmp+o5jZcUt0n2bc0dg67tvXeia7077AxePrDVOn9EsaQtDTqrow4iLAu5bQthmGKEKeCvzoSOFKfF8JB60zWW3tQISUtyFS3HPjemOHk5Lc7uLV+Yk/gNhtncusRjiYHx/MTl+fkhqywiWaQslHCBn39vNZLDp1dsmO3m53KTeNQyUhMi6STVfH9DQ/6aPQf+GSBsJ9lfPah4hHQ9P9vxyjKVKJShJKqE7em+WDilFB603Hz88Gpbl8ruOQ1KLY7aOFojiFAn3r8XXHHIAq3p0rjLVQ+daEjO5bKozaglVHVqNe23/vkQ1UhdRcfeSpXGtPXOyGlKQVpIoDTc0zKWVN1RWoRX4h3Uc7ArCaGux3+eRuFEj2XRSfiqkGgArXz741PgCjSiq0woSKr6miainnjBRB2Nab0yoVQis8zy7DYZUGnrthBSQBx+/GdKQfgB9K44VhyR4ihO9e2U4mvTLprQE9zh75cJ1ejYVVINKVorLcKMlR6EhP9uciodM0P7MsNACtPcV8z0+4Y6odgubTpRUbb1AJ7E7V/DO4S0HHlb/V2gdwKlXYficzBKgagAgAqNewGbEopDaZUUgPq5rJ6hCd/vNcdja5qKWgy66Cqw02sNMlXBRSXHDx8hsPp65jUUncbV7eWb2XC6lwhA96arikE/YR3P8AZmIJC3FFP2SdvljvAolETxGvXWXokjUenI+pURVvSZUSfCJVCuEVfB+Kf6VdePmnofTFvQfirfY+pGdH62bgOvKil5i9RV8EOBNd30HZtSgk0NQCQaZxdTwdKQdqVGcVQIL7clEiIw8iUng+lxAUHkjolVeoFeh6ZvssUfB8r9W8vJYL/Co7gcbNHc/NIWsolw1r4zs3eVbZMax6ejFiE6/x4yn+Rq43QkFNTUH+kd9skSiRtXbyx22220JQy00y2kUS20gIQgeQSNgPTCqgI6HIL+9NzJx0oBoFpw+yFrFwZk6n3Q6k4xx8yzrgxBSkOEqcX9htAqpfyGehrzpZLcPbudxaPdaXR8iM1XSAzdbZLt76AtmWythaT0UlSSkj78xxW5j9zE12OmM37RbKCuqlCtRWm2KuOmXnfSsp+X4eaZafUov26K5bpKV0q06y8tspPeoAH0UzaDmDXpc8O9d3m3tRHJcfUv8A3va4zVE1mABEhqvbl8DhV0oDlrO3ckwkm6vRnZaiSox2yhtI7AAkk08z1wIxmAsuHPORp16I+wK4a+2bGBqK167reFee+VA3oAAOgHllA4VqondA6qp3zuE+Qqemceq7ZoNVZkloOKSD8SCivz6/dnM1RvWmbFEJiKYSkcirmpY8gKAfic5/VPdb4oCisroB8k1Ua4qFQiQakqqVJKHCtJUr9frmp91bf1eKxyBabKSTsVKVQqp6DpmRoOLaKUcviANAOpzeHVIlreFSGG+I5jepFN/Wpy7clFLn7f0s7fFC23CjYqKiT3AziHFppTau+Wfe9720BAQhtPEb1qe5zn33yrldrTmV0RTeldx2ypNOnTLNniSaV+Ein0ZVXJCaFJoQFDbK0GytWhTpIBqMofiV8ss8fiWRTr5ZRJxwE/ddAkkddgCflhIA40Naipp29MshlblOPUngB5k5ycTxJA7bYgNU1anNOlPNQSNqmlTnVx73X1KrUfZT6JGwzihXGp702ywHcdcfslTWq0lkrYATuqQ4EJNOgT1/mMtKdbWt1lihQaNINPyDvX1OdCv2C46lVBHb9hsea1D4j/P7sxtq4A0rXjRNPPLu+UU66zWdgLvm66pRalOJSHHxUhKfq7VDsNviPr/45njpUr4SAn4SvcdgK5Z0VUhhtVUN1Sk0pyJ6n/bywoe4NOhKqOPfukjyR3P00p+OVzKcCjdN+vMrk4QohVKVA+nCFAimVdIcJO58u2PHaU8qgUlJoT8RoNsqQp8m1K7PJbbWoI3SFAA+e2+YbnKat8R+Y/y9pltTi+CSo0AqaAdT6ZpqTRHQA1rhUCQpC9iNxjNAqKqoqBmhluNxEMIbaR7sp40abHf1PkBhg28Ryp95fvS3Ptun+SfIZwtaPrj79zXv7hLbNfytg/2nfNVyuMSz2+TcZ8huNEitKeeecNEtoSKkk+QGeoLy5aKYj6w1XatEaemX68yPYiRUFR/U4eyEg9VHoBkDi6uVe7obzfnZce3hs/w6xshSFhKh/fSjUAuKSdm9w2DvVXSLan0xoO+w2IzOnJLfCQ3ILj0hTqlhNT7dVlZSgnqEkVpnPnxO2hqHPFRsNSuhBhd1NQsYaHfJRW1MzNeXlzXmqGQmbMW27botT/3fHTXgkHzUDVW29fXJUEuPqWEuFtCTwUoj4fPr5+QwyF0K3EJ4AmqQew7Z0hvcYzLKQopB9x1PLqsipJ+4fjgRd3T7iUyPP5I+tbVtrAGRjrcqwjONobccolToLnt8SOKa0T+PbOjSgCeVaUrt3Pb78qpxTpUtR3Wa/QOgyoJSdtszk66KcAlvzLu0pdCRs2CE/SOn353KfYalb7oSGRRR2WvdVPozjGWlKi4tIU238RB6KPbOb0g8GmypKuJU4ojutXX7qY7eahLSXU66813gtFUlkAfClXKnaiQSTl5ClIjJS4tPN394QBvQ9K5naklsKSgV5IKCT2BO9Mq4VOEuKIqo749aNonMZL6nJNToOuOtPFZSeoNMYHpluqiT33OR1qpjVOgKVzpuafhnWQQpSqKPBLLYpT5d8LKaJfTVIPtVBI9cpMUFFxxIHEto2pTYJG+XAoFBWrqdbK00KSyxUAIWCsEd+g3/AAzMgima50kuNRkmvwshIBNafET9OYk9a5Z2atFXg1Wlr3EhKgTRKtqdjnJR3r3OOhRKia0pvnMkqOVanyKsMulfHcZUJ265nuNzgWdkPXGbFhtHouQ6lsH5EnfHAJNG5pFzQKuyWtbqlgIJ+EEqp6nqcukhsElIUB2OQ57xW0Uw5w/jzLlK8ltNrWhPzUE0G+3rUZeF4maQmr4salgV/S8otfesAZK6zuKcRYfsVALu3PyiQfcKXISVKSlG6lnin0rjvOIU6QmhbaHtI/qFd1ZRl1JZ91JCgEfAU7hSldPuy76UNuJj0TRlPBVPzK7/AD32+jIMgpM3dddlVVOIH34zY7A74yRT4aig6VzqUNpQ2a1UutR6DvjBXJpoudaVptXvlalDiVVHXvlufEU2oc5uAKPyxKwQ225oMwI7Y6JbT/LAr/ad1ALH4aKbKylUyYy2kU5JWUEu8VDuD7fT+yuCpbnA9BjuA7KaSfuwJP2qrJOuXhgblbUqMmyTG554Cqg2ApCiPkFgn0Bz085LywKMWB6RKsdvfluOOyHY6HFrKuRUSK1J7k1qfU5uCCTty36Zg047GkaftjkVxDrBiMhKm1VSaIANPpBH0YpgAn4SRnms3/I6vM+JXqUB/wAmkch4BcnAlw8SSU8dhQkn0y8JsrUfiALtE8j1oT1OMEpDiEuFSUlRKqeX+22d0JU02eTYK1bCu4AI7ZFmVZ7jSiy3CfDtrEibLebjRGQVqcWaJQn1zJZ/959cFKdM2dyBCKQ5/F70wtphaT0LLYot0nc78QKb9RmzQWkh4j3BvU1zQ09peE8tNtiKHJM99BKVSHB0LaVBQQnuRU9qjVQgDCzD8EZwiS4FSdtvVCOJY6/iMVsaAaV3PsgpjeCN0dQRc/Ea/uk0NIcZiOkK/wDKokemdz4DRCjbXGtOXIHn9cbO3lT26eW/pgopaWeoIGOWlgVoflncFrANAwfYeS4Ju5yal5+580Dsrwe1faqqsGtmrkin/L36IDvtSjrVCOh6g9cQ5lyveklBjW1kNsZNAm6Q1mRAUadFLA5NnrssU264PvA1oQa+QxloBSpCkgpUCFJIqCPI+YzLcYXbTA1bQ8xotdvi91CRR9RyOv5/ygYZeafZQ+w62804OSHG1BSVDzBGxzoD1OatW+GrumlvXzRMakavuzbA2P3bqQPiXFSPsO9+A+FfoaYmQ5sa4xW5kR5L8dwfCtHQ0ND8iCCCOxBwQxDDn2jtdWnIoxw7EmXjNNHDMJTZUXIs1ZSOXtpAp2GNK/eRH3FJHIBtHnT4crHcKGX+NSSgCgNK74V8OLoCVkUA8h9IzGDULSRR3r5KtwUtyUnkQSlCU7eiRmYDLqcU6pS1dVVVtlAcfMqQDhaAulBlHnGozS3nnENtNpKlrWaJSB1JJ6DLIqogd8RtH6cV4z6hfMpCxomzv+24mvE3WUgg8D39lPfpU0+jbY2T7qTgboNysF9fMtY+N2p2HNbNPW3UniUquneVo0+RvfX2qrk9iIzaqV329xW3kDk+sPgVo6yvGZJtxvVwV9qZeFmW59AV8KfoSMEKNHZiMtsMNNstNpCENtpCUoSNgABsAPLOtNsNLazitm8MY9dyge6vZrl3FIfTZJKLBDS2WUxYiWVJ4qbSwkJI8qUpTM8/Q+m7q2pufY7XKSv7XvQ21V/FOL1MPHNSy1QUXT9nPSvumbpd+4aVuKTybdt7pLPLzUyslKh6bZC7qNR6CuSYmtWGHra6sNx9QxEFLC1E0AfRv7KjXrXjXvnovMtytsS7QZECdHakxZLamnmXU8kOIIoUkdwcx3dhDctpINee62Wl/NbOrG7TlsgVSkLKaGoI2IPbLAlKFbbGian8cSEWSV4e6ne0c+p9+2FpUuyyXVclqjggLZWf1NqUKE9UkYq9RTAS7tXW0pjdt4I8tLlt1EJG9FVPrjKJ4joR5Z2dqUqKE8W1H4QR1oNzhl+2XClqhCQAVDuab5AO61NfUgUQt6fUWWHre4auRHCjfuk7g5vlR2Zcd2PIaQ6w6gtuNrFUrSRQgjuCDic+A3qWOoDj7kdYNPzEHvivSoz05eWLzFM0tcfDe6XyBoyE/qfT0R9AkRVupaes7ywHPbbWrZ1JSobdqiu/VdhvqkxWX3GHYy3EBamXQAtsn8poSK4p3i4G2641tphxpxBnLiagjr41DjZbQw6CfRbafvxPI26dMDceawXAAbQ0rXn190cfp0vdbkl1RWlOWS0R46pSX+KAr2UBaj3Ar9488QtcTJCbMuNDcUzKnuR7c04hJPBTq0t8uuxoTuOhpi3HcXFcS42f3gUVE0/22piVqJ1Me/6UksNhDQ1HAJCtwgKUU7+fXbyqPLOdYxtfcRg8x5rfiD3MgkcORp4If7TaIdjtMS0wGQ1EhMpjso/ShIoN+5265pDQHbLpFNvLLUz0RecqgSPLHpl6YxxklTiAOmVW0gpIp1yL+J3iRafCzS7t+uqXHhzDLEdsgLfdIJCQTsNgST2APywBdKftpKmX5uNqTTkeJbH3eIkRHlKXGQTsVJVsum1SOO1SB2xJL0oWy0qprt0pgHa3guaH8QEyCAmwaodJRvRMS4U+IdNkugA/4q+uD2VNymUutLQ4hSQpC0EEKB3BB7g5APGTT51H4a3+GhAMhmMqZHVyKSh5n94lQI7/AAn8cz3Vs24jMbt1ptLl1vKJWbKHoWtP2CUq6bHrlyeKRQ7qFFA+YzDbZqLnbYc9s/BKYbfT/wASQf7c0knvvnnfCWkgr0mocA4bo0xgCMf+eGmWVSkTWlwlWzTUtcCv1+RwiRaGlHnVBtBr2oVVr6YOuhdKxtF6StlgipATDYShZrUrc6rUT3JUVGvrgJz4CbrqjRkBbiQhy/MOrQT/AHgaQ47T13QM9Fjz88L8BjAty/cnwQZ+oJCbgM2A8U+HlXID44+IUvwz8PZt9t7DT033G48cO7oQtZpyI70AJp3NM8a6d/aD8QrJqo39zUEqep5SfrMWUsqYeQD9nh0R3oUgEZ21wl9CMftnKK8JMdp5JqlxAWPkRXOoxJI43fHxjiSQZ+O8X6ppuFqdsJ9yxTW3njw5KVGdIaeSPLZSVf8ABkXpx6nJz45hCvCLVnNSRS2uEFVeooR0B3rT/wAOuB/DcW9EYccUSpbaVKqKVJAJwW/UUYBY/fUIr/TchIkj20K2gAuIQa8WxVRHruf9MyKcAUoigBPftmon2kKTuC4BU16A/wCwzG+2diBQK6D5YNlE0VK6oY9QK+quQp4/6DvFX+FWKwNRUdMz3KImdCejq/Ok0Pkex/HONjkmVao61GqgngfmNs9OXlqDTx+0tcX7VC1pp5pTt407zWthIP8Am4axR5ogdaD4h8j3yIWC8wtR2eNdbe57seQnkknqkjqk+oOxz0OsJKTypSm9emeW9TWNvwjucnUWmprF70Jc5HOS3GfS4bS4pVCpISTyRvTbpQA7gE8XGMP/AHLA9n4h/I5eS7mC4l+1kLH/AIXfwefmpXWlf6vXviVrJh+RpeauEpSJsIImxyO7jK0ugfTwp9OKTLzMqO3IjuoeZdSFocQapUk9CDjqJVRFOQV8IFK19Kd8EInmKQPGYKNpomzRFtdCPohwsd1jX6zQbvDWFx5zDclog1qlaQofzzdgR+D0qboq8TvDi8BxtttsXGyKdNecZX94wk9D7Sz060V5DBbBrnozHcbQ7mvL3t4HFvJWxsfDXLJkFf7RXhbcPFPRLcO0PITcYEgSmGVkJTIPEpKCo/ZNCSD0qKHrUeUNLfs5eIuoL+1bZOnptpY5UfmTmy200iu5B/OfIJrXbtvn0CIrjcRiSWa3QGrbb40GOKMxmkMoHklKQkfcMR9VIDen7uV8uJhSK8etPbVWnT+eLj8gR0+aj0GBt4z3mWNHuaetXJ2+alV/C4LKCAo8hV1folLfIk+oxHRIIM/DxC0aEsCXAAr6i0dvIio+4jJEN8X7P4ZzYMGNCS5HjR4zSGUAqKzxSAB0+WI2pLpo7SE9VsuuoZL9zbZVJchW+EqQ620lJUpSwmvABIrVRG2+ArsPuZpHOazMk66bo9bidrDG1jn1oANKnZcu/TGJOIEDxf8ACi6S24adRXWEpxQSl+XA4tAnzIJoPU7YJEjw/nIJLEqO8nqK1ST/ADGVkwu6ZqW+CtHjFo/QPp7gqBXKYm16j0dc3B+6i31lDqz0Ql1C2uR8t1pz0W2OKQD1GAfqfQlyn2mXbpMR3hIbKA8zRftq/KsU3BSaEHzGCH4Xarf1VphtVwaWxeLeswbkwsEFElAHJVDvxWClYPkoYQ4G9wiMLwQQd+RQ5jrWulE0ZBBG3ZKWtdHWrXum5mn7y0pcOWkBRQaLQoGqVJPYggHAF07+xbbbdqFubddTOXC2Mve4mGiKG1upBqErWVEU86DftTPS/U4ds7a4aZCQlIAAAGwA7Y+HDiSRwnDlXFpabUtakpSkVKlGgA8ziSQZftF3VMDwxmW5PH6xe32bUyFEj4nVip28kpUcjMRDYcbacUQ0kgKIFTQY10kXHxk1JHvdrhOOaVsili3Ou0T/ABCUTxVIQD1QgDik9ySfk82FMtp4yozrBPTmmgP09MFcfkLpGtA0bvtqi79OxtbG4lwq7auui6uOe+vnxAUpW9Dtv/pnGSpBNUg1TRKQOlO5OZ25KgoHao33GdGPiFTuaH17YOGqJQzh15IevniHp5XsOT4CurD5I/wq6Yu0yP3Yqs92buiUEx3QGn6dvI/7eWemryxKtximdAkxQ84wX2ltB1v7bfJJHIV7itRnl6H4RWCNcnNOXvTNvj3uFH9xKgpSW7mynYyGTWh7FaD8SST1Gep2nEPNpcbUFoUKpUOhGRvX+j2NWWhHGc5a7lAc+twLm0kFcN1IPxUP2kkVSpJ2UkkZBc24mZw1I7g0Wi1uDA/iAB7EVQPWq2RLHBagW9kMRmq8GwokJqamlSfPJ3oC0MS3HLlIbCvZWEtAjblSvL6O2B7obUJ8Q7Ku6paisykvusrSwFIZkBB/vW0q3SD+jenbyAy6UhJiWCIhH2lo9xRHdStzgnZ2jhduEmvDXvUotxC+Y6zaYtOKmmVAsmu9IJ1bbW0tSFwrjDWZFuuDOzsJ8CgWPNJ6KT0UNsSdLeLSYkxnTXiChnT+oqBKHVnjCuW9A5HcO2+1UKIIJpvk7bO5HQ+R74k37T1q1DBct16t0W4QnKKWzIbCkEjuPIjzFDhGycszyQo6MO91JkqCgCKEHcY4wHo/h1qrQ493w51S4uKBxTZdQuLkREI8mlj42yKUHUUOaWPETxUtJLd78LBPSKn6xZbm2tJ/4F/Fv882tla4VBWcscM0LBwjArHjVfeRZV4S65D/AEADDZR6/HypmZGsvF7U6lMWzRNu0oysf87epnvrQO5DLYBJ8q7bb5biaN1WhKl+u9aWPQ8A3O/Tkx2lKDbLaRydfX2Q2gbqUafLzIyJaGsd71Nqf/tB1VHVblpjKjWa0KrygsLNVOO//WWKVA6Db5KmlvC+BZ7ku/3yY7qbUrpBXdZ7aateSWW/stJHkN/XJpSmZpJq6BTsjpqU9M82+N37NeoNXaxman0tLhrFw4qkxZLxaUhYSEkpVQgpIANDQg1656SrlSaZEx5aahXc0OzXmLw3/ZGfiXJm4a2nx3WWVBYt8JRUHSDWjjhA+HzCRv5jPT1PkB6YaehrluCqfZV+GJ7y7NJrQ3JV475CNY2++afvrWtNLR1zXUNezdrQ2oJNyZH2Vo7F9veld1J+GuwGTmih+RX4ZQ7jpia4tNQkQHCiyaS1vYNb21E+x3BqSmn71kni9HV0KXEH4kKBBFD9+L4IwNNUeE9qvt2GoLTMmaa1In/5rbCErdHcOo+y6D677dcwN3jxn05RuTZdN6wYQOKX4kowZDn9S0LBRX0TmtszSs7oyELXQ49MChfiZ4mJCWR4PSC9SpUL2x7Xl9qnn28sr/FPGu/Oe2mBpLSzBG7rry57o3p8ITRNRud9txlviN5puE8kI2oNR2jS1scud6uMa3QmiAp+Qvimp6D1J8hvgZiXdPG4rqJVn0EFDikpLUq+UIO9d2mKjt8Sx5Cud7b4L256ezeNZXe4ayurW6FXNQ+qsq8244+FP01wQwKZC+bZqlbHuVyjQosCM1Ehx2o0dlAbaZaQEobSOiUgbADyx3Wm30KbdQhxs7FKwCD9Bzqcrx9MyHVTjRQDWGkWrdHVPt6SGgauN9eFfL0yIxXCHQsKKePU1pT6cGt9oPR3WlAKStCk086imAkoqK1x0KIZaJqT1oD3+nBrFbZkTg9mgPijDBLx88bo5DXh37Fehc5vMofbU06gLQoUUk9CM6Yxw4QEkawNiG7PghSqMvVQlRrRBG2KM2MmbFejLUUpebU2SOoCgR/bibdW3oE1F1YQVpSn25CB1KP1fRioxIalMoeZWFtrFQoYky8x6Ytd28NIX+7Go7PPgi2qV7F4ZaW7CloUtRCvcSP3atwOKvuO2TyB44aL09bVN3/UkVp5ockcAt1bqCT0CQamoOCxd7NAv9uet1zjIlRHxRxpdeKhWvb5YH16/Z70JLt6m7RZYlouLaw9HnNt+6ptwdOaXKhxHYoVsR5GhzmjDGNnM7SRXMbHuuk7EXvtxA8A0yO47KW6f1FaNWWpq62WezOhuEpS8yfh5DqPmO+b3AVgJJp65ArDrZOlJUbSusbVF05LNG4kqKjjbbga7lpQADSq0qhdDU7E5PW3G320uNrS4hY5JUkghQ8wR1GWfHRQMdVVS2WyVDf0zqlYXsU7+uMlRA4H8cYpKdwfoORUpkrnXNXOw416Zzp3x6EiuHJK1TI9s4THHmYj7seOZL6G1KbYCwguqAqE8jsKnap2Fc7HGriSQaKuXjTeN4dh0lptpVf/AIhMXLdT8w2OOWVobxJv6gu++JP8MbSDSPp6AGQVdQS44So/KnTBJqMeuW4+Srw80Fj3gbNlsluR4p6/WFVqBOSAa/R5bffnMfs52F0Un6o1pcUk1KZF2VQkDY7DqOowWKjD1xcbkuAIO7X4Hacs9yjzot11SEx3EOoirvDqmeSTUVT1I6bE02wQ+vXDhrjFxOacADJHDjVw4ydEgHCMemGmJJEHCcNKYabYkkcavphWtDaFLWpKUpBUpSjQJA6knsMCi/8AjQ/fbk7prwtto1Pek1S9N6QIPbmtZ2X3pQ026nplmtLslVzgFn8VPEG+QdS2mx2iLJYcVMbRHZCCp65rrRakoG4jNpKiVGnNdAPhQo4H+p/95b5qdfh7Z4r9qfWla7jOkJFWWBsSgAk0X0SrblXbbfBVh6YtPgvYbz4h6nnPX3UqowVNuLxHJxRoEsMp2CEFXFIA3pTsKZG9IwJtmszs+7kq1NqFw3G6PEUU2F7tsDuAhNBTtU5kxNsMLBNIKluQ2rzot+FyTyOdbxaB2Z3oO69B4cOHO0uMqkVxEfssqE8uVZn0tFRquK5/dLPp+k4uEYcSSjqNYxozv1e6x37fIHUKQVJPqCO2LMOdFuLAfiPoebrTknsfI+WWlwYs5otSmG3keS01p8vLI8dLSrNKMywSQkH+8iSCShweXLqD5HEmSxerHbdRWyRbLtCYnQpKODrDyeSVD/UdiNx2wNZXhrq3QyWD4Y3lr6glX72yX55b0YJqKey5Qrb2241p369RDiaiiuuiNMSu3zO7Ejav+FXRQ+WK1PLEQDmnBQSo8YZWnE+34i6QuumaOBs3BlP1u3mpoCXUbprXuMmmnta6b1Ylf8BvluuvtgFaYr6VqQD0qOo/DJG60h5tTTiErQsUUlQqFD1HfA/1F4DaB1C79ZFjbtU0bomWlRiOoV5/BRJNd9wemQugByVxId1K0XCE/OegNS47kxhKVOxkupLrYVuCpINQD2qN861BNO+ApqTwM1e0Pci3KzayQ0pIYN9bXHuLCAKBKZjKkrPn8R7bCpxCe1F4h+HVFy7VrmK0lRJaeDV9hcfL3AUOo8q8/oyMwHZXEq9EYTgXaW/aK0JdoTTd4vzFquY+B5qVGcjo5eaeXKifmquxwQY2orJMQlca9Wt9KiQlTcttQO9NqK89shLHBSBwKUOOHphSfcTyR8Y807j7stwP6Tt126ZVPVVGPWmNjd8VU6euNjnbuMNCRXqPTEUkRj4QlXTir8Mw3K+2mzJJuV0gQgKE/WJCG6VNB9ojvtiSqt1NsJUAKmgA6+mBtef2hvDq0vLjN3w3SSkbM2xhcgrPkFAca/TkbkXXxR8T57S9PaYk6VtqEhxmbflABChWiwwBVazUceVUppXrvkjGOcVVzwAhtrX188geqfGnSmnpAtkOUq/3x6qY9rtI+sOuOdkqKahG/c7jyxHjeDGrdWxozXiPr2fOitdbdakiM27tSrriQCsmu9AB5eeCLpPw+0toaOpjTljh21K6c1tJq45StOSzVR6nqcmbBzURl5IKj4YeIfiukO+Il8/gFkdIWNPWhXxFNfsvOdzTrur5DBe03pay6RtjdqsNti26I3uGmE8an9Sj1UfU1OK+w2zz/M1M4nxfumukyVt6bjLRpNUsk+yFqQtRcr04pkBtBV0HKuTgAaBRVqm8QNVo8StUaeskRkizW9x28yisgiSGnVMsbfpWtK1AHqmhxVUtbq1vLJWtRqST1yDaDfWLzc4HtqbNot9us7wOx95lk+4PIgLK9+9a5N0A1pgVjkxkuSw5NRtgdu2O2Em7kOOHDhw2QSjhIw4cSSamGmPhxJLJcLZEukcsTGEPNnsodPUHscjb+mbxZ6rsVzdLY3+rPqqB8q7H7sl+NTEkoMnXNztbgZvVrUD+pFUE/Qdj9Bxftmr7Nc6IblpadP8A03vgV9+x+g4rPx2pLZaebQ4g9UrSCD9ByNXTw8tU3kuLzhOH9HxIP/Cf7DiSUnpXCdshtltF6sV0YiOXL3orgPFCVEgAdTQjbbyyZdcSZJF/t9gXCfuF8hW12PGaU469LYQsIbSCSSVDoNznlS7MWnWGjbzqiRpOyW+3+6iVa4kSIhpyNEQui+S0AE8xzUQeh6U6YLf7Ql9NzbtXh1Cfdbfvqy9PW0KlmE3uqvlyUABXY0OJUW3Rf4f/AAxMVAhFkxzHQOI9rjxKR5bZw8XxD9uWxszJqfb813sGw/4/FM4aDL3QN6d0vaGNbxbPIlyo1su8RxEJxqc62lEoUKSSFbg7bfLBnu/hlcdU6XsStK6zvWnJlu5pcS5Lefo5sFtlXMK+FSVEVr9ryoMBSZZJcZmfpP3FfxOxuol2t8ihdbHxNK/9J9aeWejvCDVFs1vp5d4gu8JrgR9eiBY/dOgcSSnqCSkivcAY7JZCQ5pqKfmD6jwWnEraEf6NbQO1FNjk5vocuxHNI9p0b4s2m2NQWvEK00aJPvvW9yU87X9SnVmlOwFBijCsXixHK/f8QbLKS4Cj95YwC0D+dPFQqodgqqfOuT1RpjZJ8Z3QXJ+E1QKb4d6unREtK8WdStvclKU43GYQk1I4iiQCKCvfevamcm/CO4S5IlXjxL1tNeCPb/y8tMRPHlWlEDzGCGM4z7hCsluk3W6SW4kGI2XXnnDQISOv/t3O2O2V5NAmMbBqUBur9D6SsRuc65XjUrtqtzHtvyH7w8tTz61cikUIqRUCnQlRr0wHmbVa2IMm/SbE2t+5vpatVskuKdUATRPIqNVE15E/yrkr1zrlPiLJXqK9NuW/S8Z2tstaacpa+gccA+0pVNh0Ar2qSq6UszdsukO86uW2dQT1+3b4CQVmE2R2SK0P6lnYdK1zNNM6Fri9xca5DtsP/o7ZLvWtsxoa8sAJGldq6cbq8/8AoNzrkFIND6Sa0nYhFcS0udIJcmOoSAFrUN0inRIGwp5V75JPCrXEnRupG9A6ilret0yq7DcJCypZNSTFcWepH5a9qDuMKxToMQ9W6dTqazLiJc+rzGlB+HJGyo76TVCgeo3ArTtnGw/E3xXBkkOjs/P08F0MRwxk1uGRjVuXl6+K9JChFRhOB/4MeIEvXGl1ovLX1fUFqe+pXNqlAXQKhwD9K07+Va02wQMOAQRUICIINCgZ8WtY6nN1/wB3U2jUNi0ySRcdRwYipTi2uIJQyG6luu4KyKjsPOXRP+z+D4WEMm1uaJZhKqR+8ZUyPtV7qUTWv5ir1ybFNfMeozyl4sO/xLxLm+FdnkoZsVynMXe6IZP9y4G6uoA6AK4ocIH51fPKPeGNLnZBWYwvcGtzKRNGw7lKuv8AE9BxHrNph2cFrj3CcH0ymkqoSAUc0KKR5+W+1cGBpTaVgqT8JJNPIZhYisQGERojKGWGk8G20CgSkdBlytaiKHbywCvbz91Jx0A8fXmvQbGw/bRcHET6+HJf/9k="

# 品牌主标：用户确认的「灵狐主标·青玉」完整形象，内联后报告仍为自包含单文件。
_BRAND_IMAGES = {
    "jade": ("yaohu-tuzhi-fox-jade.jpg", "涂青玉·灵狐主标", "青玉护身 · 观象知机"),
}
_BRAND_B64_CACHE = {}


def _load_brand_b64(kind="jade"):
    if kind in _BRAND_B64_CACHE:
        return _BRAND_B64_CACHE[kind]
    fname = _BRAND_IMAGES.get(kind, _BRAND_IMAGES["jade"])[0]
    paths = [
        os.path.join(ROOT, "assets", "brand", fname),
        os.path.join(os.path.dirname(os.path.dirname(ROOT)), "brand", "assets", fname),
    ]
    for p in paths:
        try:
            with open(p, "rb") as f:
                data = f.read()
        except OSError:
            continue
        if data:
            b64 = base64.b64encode(data).decode("ascii")
            _BRAND_B64_CACHE[kind] = b64
            return b64
    return _MASCOT_FALLBACK_B64


def _load_mascot_b64():
    return _load_brand_b64("jade")


MASCOT_B64 = _load_mascot_b64()

_VERDICT_CLASS = {"吉": "ji", "大吉": "ji", "凶": "xiong", "中": "zhong", "中性": "zhong", "信号冲突": "xiong"}
_DIR_CLASS = {"偏涨": "ji", "震荡偏强": "ji", "震荡": "zhong",
              "震荡偏弱": "xiong", "偏跌": "xiong"}


def _e(s):
    return _html.escape(str(s or ""))


# 报告成品禁止出现 emoji/pictograph（保留卦象 ☰☱☲☳☴☵☶☷ 与版面符号 ✓✗★○● 等文本记号）。
_OUT_EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\u2600-\u2604\u2607-\u262F\u2638-\u26FF\u2705\u274C\u274E"
    "\u2B00-\u2BFF\uFE0F\u200D]+[ \t]?"
)


def _strip_emoji_output(html):
    """清掉成品里的 emoji 与表情符号；图形化圆圈/警示标/对勾全部转为纯文字版式。"""
    html = html.replace("\u2796", "—")
    html = _OUT_EMOJI_RE.sub("", html)
    # 去掉图标后残留的空括号（如「（★）」被清成「（）」）
    return re.sub(r"[（(]\s*[）)]", "", html)


_TOUZI_PAN_CSS = r"""
/* ===== 投资占验：六爻 × 梅花双盘 ===== */
.pn-touzi{background:#fff!important}
.pn-touzi .tz-top{display:flex;align-items:center;justify-content:space-between;gap:4mm;flex-wrap:wrap;padding:3mm 4mm;border-bottom:1px solid var(--line2)}
.pn-touzi .tz-title{font-family:var(--serif);font-size:9.6pt;font-weight:700;color:var(--ink);letter-spacing:.04em}
.pn-touzi .tz-metrics{display:flex;flex-wrap:wrap;gap:2mm}
.pn-touzi .tz-metric{display:flex;align-items:baseline;gap:1.4mm;padding:1.4mm 2.4mm;border:1px solid var(--line2);background:#FAFAF8}
.pn-touzi .tz-metric span{font-family:var(--sans);font-size:6.2pt;font-weight:700;letter-spacing:.12em;color:var(--muted)}
.pn-touzi .tz-metric b{font-size:8pt;color:var(--ink)}
.pn-touzi .tz-grid{display:grid;grid-template-columns:minmax(0,1.12fr) minmax(0,.88fr);gap:0}
.pn-touzi .tz-panel{padding:4mm 4.2mm 4.4mm;min-width:0}
.pn-touzi .tz-hex{border-right:1px solid var(--line2)}
.pn-touzi .tz-ph{display:flex;align-items:baseline;gap:2.4mm;margin-bottom:3mm;padding-bottom:2mm;border-bottom:1px solid var(--line)}
.pn-touzi .tz-ph b{font-family:var(--sans);font-size:7.2pt;font-weight:800;letter-spacing:.16em;color:var(--fox-deep)}
.pn-touzi .tz-ph span{font-size:8.2pt;color:var(--ink2);font-weight:600}
.tz-hexbody{display:flex;flex-direction:column;gap:2.2mm}
.tz-line{display:grid;grid-template-columns:5mm 21mm minmax(30mm,1fr) auto;align-items:center;gap:2mm;min-height:4.2mm}
.tz-pos{font-style:normal;font-size:6.4pt;color:var(--faint);text-align:center}
.tz-q{font-size:7.6pt;color:var(--ink2);white-space:nowrap}
.tz-q .tz-br{display:inline-block;margin-left:1.4mm;font-family:var(--serif);font-weight:700;color:var(--ink)}
.tz-bar{display:flex;gap:4mm;height:2.4mm;align-items:stretch;width:100%;max-width:38mm}
.tz-bar b{display:block;flex:1;height:100%;background:var(--ink)}
.tz-bar.moving b{background:var(--fox)}
.tz-tags{display:flex;gap:1mm;justify-content:flex-end;min-width:7mm}
.tz-tag{font-style:normal;display:inline-flex;align-items:center;justify-content:center;min-width:4.6mm;height:4.6mm;padding:0 1mm;font-size:5.8pt;font-weight:700;color:var(--ink2);border:1px solid var(--line2);background:#fff}
.tz-tag.hot{color:#fff;background:var(--fox);border-color:var(--fox)}
.tz-hnote{margin-top:3.2mm;padding-top:2.4mm;border-top:1px solid var(--line);font-size:7.4pt;line-height:1.8;color:var(--muted)}
.tz-gua-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:2mm}
.tz-gua{padding:2.4mm 2mm;border:1px solid var(--line);background:#FAFAF8;text-align:center}
.tz-gua>span{display:block;font-family:var(--sans);font-size:6pt;font-weight:700;letter-spacing:.14em;color:var(--muted)}
.tz-gua>b{display:block;margin:1.2mm 0 2mm;font-family:var(--serif);font-size:8.2pt;color:var(--ink);white-space:nowrap}
.tz-glines{display:flex;flex-direction:column;gap:1.2mm;width:100%;max-width:20mm;margin:0 auto}
.tz-gbar{display:flex;gap:2.2mm;height:1.9mm;align-items:stretch}
.tz-gbar b{display:block;flex:1;height:100%;background:var(--ink)}
.tz-gbar.moving b{background:var(--fox)}
.tz-mp{display:flex;flex-wrap:wrap;gap:1.6mm 3mm;margin-top:3mm;padding-top:2.6mm;border-top:1px solid var(--line);font-size:7.6pt;line-height:1.8;color:var(--ink2)}
.tz-mp span{display:inline-block}
.tz-data{padding:2.2mm 4.2mm;border-top:1px solid var(--line2);font-size:7pt;color:var(--muted);background:#FAFAF8}
@media screen and (max-width:760px){
.pn-touzi .tz-grid{grid-template-columns:1fr}
.pn-touzi .tz-hex{border-right:0;border-bottom:1px solid var(--line2)}
.tz-line{grid-template-columns:5mm 18mm minmax(24mm,1fr) auto}
}
/* ===== 紫微：十二宫环 + 中宫 ===== */
.pn-ziwei .zw-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));
grid-template-rows:repeat(4,minmax(17mm,auto));gap:1.2mm;padding:3mm}
.pn-ziwei .zw-cell{grid-row:var(--r);grid-column:var(--c);border:1px solid var(--line);
background:#fff;padding:1.8mm 1.8mm 2mm;min-width:0}
.pn-ziwei .zw-cell.center{grid-row:2 / span 2;grid-column:2 / span 2;background:#FAFAF8;
border-color:var(--line2);padding:2.6mm 3mm}
.pn-ziwei .zw-name{font-size:7.2pt;font-weight:700;letter-spacing:.04em;color:var(--fox-deep);margin-bottom:1mm}
.pn-ziwei .zw-line{font-size:7.6pt;line-height:1.75;color:var(--ink2)}
.pn-ziwei .zw-cell.center .zw-name{font-size:8.4pt}
/* ===== 失物续盘：金口诀四位 + 断语 ===== */
.pn-jinkou .jk-notes{display:grid;gap:1.2mm;margin:0 3mm 3mm;padding-top:2.4mm;
border-top:1px solid var(--line)}
.pn-jinkou .jk-note{font-size:7.8pt;line-height:1.75;color:var(--ink2)}
.pn-jinkou .jk-note.key{color:var(--fox-deep);font-weight:700}
@media screen and (max-width:760px){
.pn-ziwei .zw-grid{grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:none}
.pn-ziwei .zw-cell,.pn-ziwei .zw-cell.center{grid-row:auto;grid-column:auto}
}
"""


# 视觉精修层：注入在最后，统一细线分格、去色块、去圆角，向品牌样图的克制感靠拢
_POLISH_CSS = r"""
/* ===== 视觉精修：紫微星图 / 太乙十六宫 / 九宫盘 / 十二时辰 ===== */
/* 紫微：整版星图，细线分宫，中宫置局牌 */
.pn-ziwei{background:#fff!important}
.pn-ziwei .zw-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));
grid-template-rows:repeat(4,minmax(24mm,auto));gap:.5pt;padding:0;background:var(--line2);
border-top:1pt solid var(--line2);border-radius:0}
.pn-ziwei .zw-cell{grid-row:var(--r);grid-column:var(--c);display:flex;flex-direction:column;
min-width:0;min-height:24mm;padding:2.8mm 3.2mm 2.4mm;background:#fff;border:0;
border-radius:0!important;box-shadow:none}
.pn-ziwei .zw-cell.noble{background:#FCFAF6}
.pn-ziwei .zw-head{display:flex;align-items:baseline;gap:1.8mm;padding-bottom:1.4mm;
border-bottom:.5pt solid var(--line)}
.pn-ziwei .zw-br{font-family:var(--serif);font-size:11.6pt;line-height:1;color:var(--ink);font-weight:700}
.pn-ziwei .zw-cell.noble .zw-br{color:var(--fox-deep)}
.pn-ziwei .zw-pal{margin-left:auto;font-size:6.8pt;font-weight:700;letter-spacing:.14em;
color:var(--muted);white-space:nowrap}
.pn-ziwei .zw-cell.noble .zw-pal{color:var(--fox-deep)}
.pn-ziwei .zw-stars{display:flex;flex-direction:column;gap:.6mm;padding-top:1.6mm;flex:1 1 auto}
.pn-ziwei .zw-star{font-family:var(--serif);font-size:8.6pt;font-weight:700;line-height:1.5;color:var(--ink)}
.pn-ziwei .zw-star.sub{font-family:var(--sans);font-size:7.4pt;font-weight:400;line-height:1.6;color:var(--muted)}
.pn-ziwei .zw-star.empty{font-weight:400;color:var(--ink2)}
.pn-ziwei .zw-kong{display:inline-block;margin-right:1mm;padding:.2mm 1mm;vertical-align:1px;
font-family:var(--sans);font-size:6.2pt;font-weight:700;letter-spacing:.1em;color:var(--faint);
border:.5pt solid var(--line2)}
.pn-ziwei .zw-foot{display:flex;align-items:center;justify-content:space-between;gap:1.4mm;
margin-top:1.4mm;padding-top:1.2mm;border-top:.5pt dotted var(--line)}
.pn-ziwei .zw-range{font-family:var(--num);font-size:6.2pt;letter-spacing:.06em;color:var(--faint)}
.pn-ziwei .zw-shen{display:inline-flex;align-items:center;justify-content:center;
width:4.2mm;height:4.2mm;font-size:5.8pt;font-weight:700;color:#fff;background:var(--fox-deep)}
.pn-ziwei .zw-cell.center{grid-row:2 / span 2;grid-column:2 / span 2;align-items:center;
justify-content:center;padding:4mm;background:#FCFBF8}
.pn-ziwei .zw-plaque{position:relative;display:flex;flex-direction:column;align-items:center;
justify-content:center;width:100%;max-width:72mm;padding:5mm 6mm 4.6mm;background:#fff;
border:.5pt solid var(--line2)}
.pn-ziwei .zw-plaque::before{content:"";position:absolute;inset:1.3mm;border:.5pt solid var(--line);
opacity:.6;pointer-events:none}
.pn-ziwei .zw-c-cap{font-size:6.2pt;font-weight:700;letter-spacing:.42em;text-indent:.42em;color:var(--muted)}
.pn-ziwei .zw-c-name{margin-top:1mm;font-family:var(--serif);font-size:17pt;line-height:1.3;
color:var(--fox-deep);letter-spacing:.06em}
.pn-ziwei .zw-c-rule{display:block;width:10mm;height:.5pt;background:var(--line2);margin:2.4mm 0}
.pn-ziwei .zw-hua-grid{display:grid;grid-template-columns:repeat(2,auto);gap:1.2mm 4mm}
.pn-ziwei .zw-hua{display:inline-flex;align-items:center;gap:1.4mm;font-size:7.4pt;
color:var(--ink2);letter-spacing:.04em}
.pn-ziwei .zw-hua i{font-style:normal;display:inline-flex;align-items:center;justify-content:center;
width:4.4mm;height:4.4mm;font-size:5.8pt;font-weight:700;color:#fff;font-family:var(--sans)}
.pn-ziwei .zw-hua i.zw-h-lu{background:#3E7A68}
.pn-ziwei .zw-hua i.zw-h-quan{background:#B0483A}
.pn-ziwei .zw-hua i.zw-h-ke{background:#8A7436}
.pn-ziwei .zw-hua i.zw-h-ji{background:#3A4753}

/* 太乙：十六宫环 + 中央局牌 */
.pn-ring .rn-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));
grid-template-rows:repeat(5,minmax(15mm,auto));gap:.5pt;padding:0;background:var(--line2);
border-top:1pt solid var(--line2);border-radius:0}
.pn-ring .rn-cell{grid-row:var(--r);grid-column:var(--c);display:flex;flex-direction:column;
align-items:center;justify-content:center;gap:.7mm;min-height:15mm;background:#fff;border:0;
border-radius:0!important;font-family:var(--serif);font-size:11pt;color:var(--ink);box-shadow:none}
.pn-ring .rn-cell.corner{background:#FCFBF8}
.pn-ring .rn-cell.corner b{font-size:9.2pt;color:var(--fox-deep);letter-spacing:.08em}
.pn-ring .rn-cell.hot{background:#FEFCF9;box-shadow:inset 0 0 0 .8pt var(--fox)}
.pn-ring .rn-cell.hot b{color:var(--fox-deep)}
.pn-ring .rn-cell em{display:inline-flex;align-items:center;gap:.8mm;font-style:normal;
font-family:var(--sans);font-size:6.4pt;font-weight:700;letter-spacing:.08em;color:var(--fox-deep)}
.pn-ring .rn-cell em::before{content:"";display:inline-block;width:1.3mm;height:1.3mm;background:var(--fox)}
.pn-ring .rn-center{grid-row:2 / span 3;grid-column:2 / span 3;display:flex;align-items:center;
justify-content:center;background:#FCFBF8;padding:4mm}
.pn-ring .rn-plaque{position:relative;display:flex;flex-direction:column;align-items:center;
justify-content:center;min-width:50%;padding:4.6mm 8mm;background:#fff;border:.5pt solid var(--line2)}
.pn-ring .rn-plaque::before{content:"";position:absolute;inset:1.3mm;border:.5pt solid var(--line);
opacity:.6;pointer-events:none}
.pn-ring .rn-c-cap{font-size:6.2pt;font-weight:700;letter-spacing:.4em;text-indent:.4em;color:var(--muted)}
.pn-ring .rn-c-name{margin-top:.6mm;font-family:var(--serif);font-size:17pt;line-height:1.3;
color:var(--fox-deep);letter-spacing:.06em}
.pn-ring .rn-c-rule{display:block;width:9mm;height:.5pt;background:var(--line2);margin:2.2mm 0}
.pn-ring .rn-c-sub{font-size:7pt;letter-spacing:.08em;color:var(--muted)}

/* 奇门 / 风水：九宫表格式细线，去掉成片底色，只留宫首细标 */
.palace-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.5pt;padding:0;
background:var(--line2);border-top:1pt solid var(--line2);border-radius:0!important}
.palace{position:relative;min-width:0;min-height:22mm;padding:3.4mm 3.4mm 3mm;background:#fff;
border:0!important;border-radius:0!important;box-shadow:none!important}
.palace::before{content:"";position:absolute;left:3.4mm;top:0;width:7mm;height:1.3pt;background:var(--line2)}
.palace.ji::before{background:var(--jade-deep)}
.palace.xiong::before{background:var(--cinnabar)}
.palace.ji,.palace.xiong{background:#fff}
.palace-grid .palace:nth-child(5){background:#FCFBF8}
.palace .p-name{margin-top:1.2mm;font-size:6.8pt;letter-spacing:.18em;color:var(--muted)}
.palace .p-gate{margin-top:.8mm;font-family:var(--serif);font-size:13pt;font-weight:700;
line-height:1.25;color:var(--ink)}
.palace.ji .p-gate{color:var(--jade-deep)}
.palace.xiong .p-gate{color:var(--cinnabar)}
.palace .p-star{margin-top:.6mm;font-family:var(--serif);font-size:9.2pt;font-weight:600;color:var(--ink)}
.palace .p-god{margin-top:.5mm;font-size:7.2pt;color:var(--muted)}
.palace .p-gan{margin-top:1.8mm;font-family:var(--num);font-size:9.2pt;letter-spacing:.02em}
.palace .p-mark{margin-top:1mm;font-size:6.8pt;color:var(--cinnabar);letter-spacing:.08em}
.palace .p-x{margin-top:.4mm;font-size:7.6pt;color:var(--ink2);line-height:1.7}

/* 择日：头卡与时辰轴统一成细线表格 */
.pn-hours .hr-head{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.5pt;padding:0;
background:var(--line2);border-top:1pt solid var(--line2);border-radius:0}
.pn-hours .hr-h{display:flex;flex-direction:column;gap:.7mm;padding:2.6mm 3.4mm 2.8mm;
background:#FCFBF8;border-radius:0!important}
.pn-hours .hr-h i{font-style:normal;font-size:6.2pt;letter-spacing:.18em;color:var(--faint)}
.pn-hours .hr-h b{font-family:var(--serif);font-size:10.6pt;color:var(--ink)}
.pn-hours .hr-axis{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:.5pt;margin:0;
background:var(--line2);border:0;border-top:.5pt solid var(--line2);border-bottom:.5pt solid var(--line2)}
.pn-hours .hr-c{display:flex;flex-direction:column;align-items:center;gap:.6mm;
padding:2.8mm 0 2.6mm;background:#fff}
.pn-hours .hr-c b{font-family:var(--serif);font-size:11pt;color:var(--ink)}
.pn-hours .hr-c span{font-size:7.2pt;color:var(--faint)}
.pn-hours .hr-c.bad{background:#FDF7F4}
.pn-hours .hr-c.bad span{color:var(--cinnabar)}
.pn-hours .hr-c.good{background:#F6FAF7}
.pn-hours .hr-c.good span{color:var(--jade-deep)}

@media screen and (max-width:760px){
.pn-ziwei .zw-grid{grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:none}
.pn-ziwei .zw-cell,.pn-ziwei .zw-cell.center{grid-row:auto;grid-column:auto;min-height:0}
.pn-ziwei .zw-cell.center{grid-column:span 2;min-height:40mm}
.pn-ziwei .zw-plaque{padding:4mm 4mm 3.6mm}
.pn-ziwei .zw-c-name{font-size:14pt}
.pn-ring .rn-grid{grid-template-columns:repeat(5,minmax(0,1fr));grid-template-rows:repeat(5,minmax(12mm,auto))}
.pn-ring .rn-cell{min-height:12mm;font-size:9.6pt}
.pn-ring .rn-plaque{min-width:0;width:88%;padding:3.4mm 4mm}
.pn-ring .rn-c-name{font-size:13pt}
.pn-ring .rn-c-sub{font-size:6pt;text-align:center}
.pn-hours .hr-head{grid-template-columns:1fr 1fr}
.pn-hours .hr-axis{grid-template-columns:repeat(6,minmax(0,1fr))}
}
"""


# 编辑设计层：把后加的彩色卡片体系收拢成「白纸 + 细线 + 衬线标题」的档案版式
_EDITORIAL_CSS = r"""
/* ===== 编辑设计层：去卡化，统一为细线档案 ===== */
/* 章内小节标题：编号 + 衬线题 + 细线 */
.source-sub .h3-plate,.source-sub .h3-plate.long{display:flex!important;align-items:baseline!important;flex-wrap:wrap;
gap:1.4mm 2.4mm!important;width:100%!important;margin:0 0 2.6mm!important;padding:0 0 1.8mm!important;
border:0!important;border-bottom:.5pt solid var(--line2)!important;border-radius:0!important;
background:none!important;box-shadow:none!important;clip-path:none!important}
.source-sub .h3-n,.source-sub .h3-plate.long .h3-n{display:inline!important;min-width:0!important;padding:0!important;
border:0!important;background:none!important;color:var(--fox-deep)!important;font-family:var(--num)!important;
font-size:8pt!important;font-weight:700!important;letter-spacing:.04em;line-height:1.5;opacity:.95}
.source-sub .h3-t,.source-sub .h3-plate.long .h3-t{font-family:var(--serif)!important;font-size:11.6pt!important;
font-weight:700!important;color:var(--ink)!important;letter-spacing:.03em;line-height:1.5}

/* 表题 / 图题：小号疏排 + 方形锚点 */
.tbl-cap,.tb-cap{margin:3.4mm 0 2mm!important;padding:0 0 1.4mm!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;background:none!important;font-family:var(--sans)!important;
font-size:6.8pt!important;font-weight:700!important;letter-spacing:.16em;color:var(--muted)!important}
.tbl-cap::before,.tb-cap::before{content:"";display:inline-block;width:1.4mm;height:1.4mm;margin-right:2mm;
background:var(--fox-deep);vertical-align:1px}

/* 盘眼：无框条目，首格以细线点题 */
.pan-essence{margin:0 0 5mm!important;padding:0!important;border:0!important;
border-top:1.2pt solid var(--ink)!important;border-bottom:1pt solid var(--line2)!important;
border-radius:0!important;background:#fff!important;box-shadow:none!important}
.pan-essence .pe-title{display:flex!important;align-items:baseline!important;gap:3mm;margin:0!important;
padding:2.6mm 0 2mm!important;font-family:var(--serif);font-size:10.6pt;font-weight:700;
color:var(--ink)!important;letter-spacing:.12em;border-bottom:.5pt solid var(--line)}
.pan-essence .pe-title::before{display:none!important}
.pan-essence .pe-title small{margin-left:auto;font-family:var(--sans);font-size:6.8pt;font-weight:500;
color:var(--muted);letter-spacing:.04em}
.pan-essence .pe-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(30mm,1fr));gap:0 6mm;border:0}
.pan-essence .pe-item{position:relative;min-width:0;padding:2.6mm 0 2.8mm!important;border:0!important;
border-bottom:.5pt dotted var(--line2)!important;border-radius:0!important;background:#fff!important;
box-shadow:none!important}
.pan-essence .pe-item::before,.pan-essence .pe-item::after{display:none!important}
.pan-essence .pe-item span{display:block!important;margin-bottom:.8mm;padding:0!important;border:0!important;
border-left:0!important;background:none!important;color:var(--muted)!important;font-size:6.3pt;
font-weight:700;letter-spacing:.14em;line-height:1.6}
.pan-essence .pe-item b{display:block;font-family:var(--serif);font-size:8.7pt;font-weight:600;
line-height:1.68;color:var(--ink);overflow-wrap:anywhere}
.pan-essence .pe-item:first-child{background:#FCFBF8!important;padding-left:2.4mm!important;
padding-right:2.4mm!important;border-top:1pt solid var(--fox-deep)!important;box-shadow:none!important}
.pan-essence .pe-item:first-child span{color:var(--fox-deep)!important}
.pan-essence .pe-item:first-child b{font-size:9.4pt;color:var(--ink)!important}

/* 盘面影响总表：档案编号 + 细线三栏 */
.imp-list{display:block!important;margin:2.8mm 0 5mm!important;padding:0!important;border:0!important;
border-top:1.2pt solid var(--ink)!important;border-bottom:1pt solid var(--line2)!important;
border-radius:0!important;background:#fff!important;overflow:visible!important;box-shadow:none!important;counter-reset:imp}
.imp-overview{padding:3mm 0 2.8mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;background:#fff!important}
.imp-row{grid-template-columns:48mm 22mm minmax(0,1fr)!important;gap:0 4mm!important;align-items:start!important;
padding:2.8mm 0 2.8mm 10mm!important;margin:0!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
border-radius:0!important;background:#fff!important;box-shadow:none!important}
.imp-row:last-child{border-bottom:0!important}
.imp-row::after{display:none!important}
.imp-row::before{left:0!important;top:3mm!important;font-family:var(--num)!important;font-size:6.3pt!important;
font-weight:600!important;color:var(--faint)!important;letter-spacing:.04em}
.imp-head{padding:2.2mm 0 1.8mm 10mm!important;border-bottom:.5pt solid var(--line)!important;
grid-template-columns:48mm 22mm minmax(0,1fr)!important;gap:0 4mm!important;background:#fff!important;
font-size:6.2pt!important;color:var(--faint)!important;letter-spacing:.14em!important}
.imp-h{display:block!important;min-width:0}
.imp-h b{display:flex!important;align-items:baseline!important;gap:1.6mm!important;font-family:var(--serif)!important;
font-size:9.4pt!important;font-weight:700!important;line-height:1.55!important;color:var(--ink)!important}
.imp-h b::before{display:none!important}
.imp-h span{display:block!important;margin-top:.6mm!important;font-size:7.4pt!important;line-height:1.65!important;
color:var(--muted)!important;overflow-wrap:anywhere}
.imp-b{display:contents!important}
.imp-b .imp-tag,.imp-tag{grid-column:2;display:inline-flex!important;align-items:center!important;gap:1.4mm;
justify-self:start;align-self:start;width:auto!important;margin:0!important;padding:0!important;border:0!important;
border-radius:0!important;background:none!important;box-shadow:none!important;color:var(--muted)!important;
font-family:var(--sans)!important;font-size:6.6pt!important;font-weight:700!important;letter-spacing:.12em!important;
line-height:1.8!important;white-space:nowrap!important}
.imp-tag::before{content:"";flex:0 0 auto;width:1.4mm;height:1.4mm;background:var(--impc);display:inline-block}
.imp-b p,.imp-b>span:not(.imp-tag){grid-column:3;min-width:0;font-size:8.8pt!important;line-height:1.84!important;
color:var(--ink2)!important;margin:0!important;overflow-wrap:anywhere}
.imp-more{margin:0 0 4.6mm!important;padding:0!important;border:0!important;border-top:.5pt solid var(--line)!important;
border-bottom:.5pt solid var(--line)!important;border-radius:0!important;background:transparent!important;overflow:visible!important}
.imp-more summary{padding:2.6mm 0!important;color:var(--muted)!important;font-family:var(--sans)!important;
font-size:7.2pt!important;font-weight:700!important;letter-spacing:.12em}
.imp-more[open] summary{border-bottom:.5pt solid var(--line)!important}
.imp-more .imp-list{margin:0!important;border:0!important;counter-reset:imp}
.imp-more .imp-row{grid-template-columns:44mm 22mm minmax(0,1fr)!important;padding-left:10mm!important;background:#fff!important}
.imp-more .imp-row::before{display:block!important}

/* 记录卡：两栏档案条目，去掉彩条与厚卡 */
.tb-rcs{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:0 8mm!important;
align-items:stretch!important;counter-reset:rci;margin:2.8mm 0 5mm!important;border:0!important;
border-top:1.2pt solid var(--ink)!important;border-bottom:1pt solid var(--line2)!important;background:#fff!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars){display:grid!important;
grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:0 8mm!important;background:#fff!important;
border:0!important;border-top:1.2pt solid var(--ink)!important;border-bottom:1pt solid var(--line2)!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars)>.tb-rc{flex:none!important;min-width:0!important}
.tb-rc{--rcc:var(--fox-deep);display:flex!important;flex-direction:column!important;gap:0!important;
padding:3.2mm 0 3.4mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
border-radius:0!important;background:#fff!important;box-shadow:none!important;counter-increment:rci;overflow:visible!important}
.tb-rc-k{position:relative!important;display:flex!important;align-items:baseline!important;gap:2mm!important;
margin:0!important;padding:0 0 1.4mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
background:none!important;font-family:var(--serif)!important;font-size:11.2pt!important;font-weight:700!important;
color:var(--ink)!important;letter-spacing:.04em;line-height:1.45!important}
.tb-rc-k::before{content:""!important;flex:0 0 auto!important;width:1.5mm!important;height:1.5mm!important;
background:var(--ink2)!important;border-radius:0!important;box-shadow:none!important;align-self:center!important}
.tb-rc-k::after{content:counter(rci,decimal-leading-zero)!important;margin-left:auto!important;
font-family:var(--num)!important;font-size:6.3pt!important;font-weight:600!important;color:var(--faint)!important;
opacity:1!important;letter-spacing:.04em}
.tb-rc .tb-rc-body{display:grid!important;grid-template-columns:1fr 1fr!important;gap:0 5mm!important;
padding:1.2mm 0 0!important;align-items:start!important}
.tb-rc .tb-rc-body span{display:flex!important;flex-direction:column!important;gap:.3mm!important;min-width:0!important;
padding:1.5mm 0 1.4mm!important;border:0!important;border-bottom:.5pt dotted var(--line2)!important;
border-radius:0!important;background:transparent!important;font-size:8.7pt!important;font-weight:500!important;
color:var(--ink2)!important;line-height:1.65!important;overflow-wrap:anywhere}
.tb-rc .tb-rc-body i{display:block!important;margin:0!important;font-style:normal!important;font-size:6.2pt!important;
font-weight:700!important;letter-spacing:.1em;color:var(--muted)!important;opacity:1!important;line-height:1.45!important}

/* 判定卡：只留细线分栏与语义点 */
.tb-vds{display:flex!important;flex-direction:column!important;gap:0!important;margin:2.8mm 0 5mm!important;
border-top:1.2pt solid var(--ink)!important;border-bottom:1pt solid var(--line2)!important}
.tb-vd{--vdc:var(--fox-deep);display:flex!important;flex-direction:column!important;gap:0!important;padding:0!important;
background:#fff!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
border-left:1.4pt solid var(--vdc)!important;border-radius:0!important;box-shadow:none!important;overflow:visible!important}
.tb-vd:last-child{border-bottom:0!important}
.tb-vd.ji{--vdc:var(--jade-deep)}
.tb-vd.xiong{--vdc:var(--cinnabar)}
.tb-vd.zhong{--vdc:var(--fox-deep)}
.tb-vd-h{display:flex!important;align-items:baseline!important;justify-content:space-between!important;
gap:3mm!important;flex-wrap:wrap!important;padding:2.8mm 0 1.8mm 3mm!important;border:0!important;background:none!important}
.tb-vd-h b{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;
color:var(--ink)!important;line-height:1.5!important}
.tb-vd-badge{display:inline-flex!important;align-items:center!important;gap:1.2mm;flex:0 1 auto!important;
max-width:100%!important;padding:0!important;border:0!important;background:none!important;color:var(--vdc)!important;
box-shadow:none!important;font-family:var(--sans)!important;font-size:6.4pt!important;font-weight:700!important;
letter-spacing:.1em;line-height:1.7!important;white-space:normal!important;word-break:break-word!important;text-align:left!important}
.tb-vd-badge::before{content:"";width:1.2mm;height:1.2mm;background:var(--vdc);display:inline-block;flex:0 0 auto}
.tb-vd-badge b{font:inherit!important;font-weight:800!important;color:inherit!important;margin:0!important}
.tb-vd .tb-rc-body{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(40mm,1fr))!important;
gap:1.2mm 5mm!important;padding:0 0 3.2mm 3mm!important}
.tb-vd .tb-rc-body span{font-size:8.7pt!important;color:var(--ink2)!important;line-height:1.78!important}
.tb-vd .tb-rc-body i{display:block!important;margin-bottom:.3mm!important;font-style:normal!important;
font-size:6.2pt!important;font-weight:700!important;letter-spacing:.1em;color:var(--muted)!important}

/* 键值阵：目录式指标栏 */
.tb-kv{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(52mm,1fr))!important;
gap:0 7mm!important;counter-reset:none;margin:2.8mm 0 5mm!important;border:0!important;
border-top:1.2pt solid var(--ink)!important;border-bottom:1pt solid var(--line2)!important;background:#fff!important}
.tb-kv:has(> .tb-kv-item:nth-child(4):last-child){grid-template-columns:repeat(2,minmax(0,1fr))!important}
.tb-kv-item{--kvc:var(--fox-deep);display:flex!important;flex-direction:column!important;gap:.6mm!important;
padding:3mm 0 3.2mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
border-radius:0!important;background:#fff!important;box-shadow:none!important;counter-increment:none;overflow:visible!important}
.tb-kv-item::after{display:none!important}
.tb-kv-item i{align-self:flex-start!important;padding:0!important;border:0!important;border-left:0!important;
background:none!important;color:var(--muted)!important;font-style:normal!important;font-size:6.3pt!important;
font-weight:700!important;letter-spacing:.14em;line-height:1.7!important}
.tb-kv-item b{padding-right:0!important;font-family:var(--serif)!important;font-size:10.4pt!important;
font-weight:600!important;color:var(--ink)!important;line-height:1.65!important}
.tb-kv-note{display:block!important;margin-top:.8mm!important;padding-top:.8mm!important;
border-top:.5pt dotted var(--line2)!important;font-size:7.6pt!important;color:var(--muted)!important;line-height:1.7!important}

/* 字段卡：报纸栏式条目 */
.fc-grid,.fc-grid.fc-metric{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(58mm,1fr))!important;
gap:0 7mm!important;margin:2.8mm 0 5mm!important;counter-reset:fci;border:0!important;
border-top:1.2pt solid var(--ink)!important;border-bottom:0!important;background:#fff!important}
.fc{--fcc:var(--fox-deep);position:relative!important;counter-increment:fci;display:flex!important;
flex-direction:column!important;min-width:0;padding:3.2mm 0 3.4mm!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;border-radius:0!important;background:#fff!important;
box-shadow:none!important;overflow:visible!important}
.fc-grid>.fc,.fc-grid.fc-metric>.fc{flex:none!important;min-width:0!important;padding:3.2mm 0 3.4mm!important;
border:0!important;border-bottom:.5pt solid var(--line)!important;border-radius:0!important;
background:#fff!important;box-shadow:none!important}
.fc header{display:flex!important;align-items:baseline!important;gap:2mm!important;margin:0 0 1.2mm!important;
padding:0 0 1.4mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;background:none!important}
.fc header::before{content:""!important;flex:0 0 auto!important;width:1.5mm!important;height:1.5mm!important;
background:var(--ink2)!important;border-radius:0!important;box-shadow:none!important;align-self:center}
.fc header b{font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:700!important;
line-height:1.5!important;color:var(--ink)!important;letter-spacing:.03em}
.fc header::after{content:counter(fci,decimal-leading-zero)!important;margin-left:auto!important;flex:0 0 auto!important;
font-family:var(--num)!important;font-size:6.3pt!important;font-weight:600!important;color:var(--faint)!important;
opacity:1!important;letter-spacing:.04em}
.fc-body{display:grid!important;gap:0!important;flex:1 1 auto;padding:0!important}
.fc-f{display:grid!important;grid-template-columns:15mm minmax(0,1fr)!important;column-gap:3mm!important;
align-items:baseline!important;margin:0!important;padding:1.5mm 0!important;border:0!important;
border-bottom:.5pt dotted var(--line2)!important}
.fc-f:last-child{border-bottom:0!important}
.fc-f i{display:inline!important;min-width:0!important;padding:0!important;background:none!important;
color:var(--faint)!important;font-style:normal!important;font-size:6.3pt!important;font-weight:700!important;
letter-spacing:.1em;line-height:1.8;text-align:left!important;white-space:normal!important}
.fc-f span{font-size:8.8pt!important;line-height:1.78!important;color:var(--ink2)!important;overflow-wrap:anywhere}
.fc-f span b{font-size:9pt!important;color:var(--ink)!important;font-weight:700}

/* 九宫明细：去掉外框与色条，按宫编号分段 */
.palace-detail{margin:2.8mm 0 5mm!important;border:0!important;border-top:1.2pt solid var(--ink)!important;
border-bottom:1pt solid var(--line2)!important;border-radius:0!important;background:#fff!important;overflow:visible!important}
.pd-row{display:grid!important;grid-template-columns:16mm minmax(0,1fr)!important;gap:4mm!important;
align-items:start!important;padding:3mm 0 3.2mm!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;border-left:0!important;background:#fff!important}
.pd-row:last-child{border-bottom:0!important}
.pd-row.ji,.pd-row.xiong{background:#fff!important}
.pd-head{display:flex!important;flex-direction:column!important;gap:.5mm!important;padding:0!important;border:0!important}
.pd-head b{display:inline-flex!important;align-items:baseline!important;gap:1.4mm;font-family:var(--serif)!important;
font-size:10.8pt!important;font-weight:700!important;color:var(--ink)!important;letter-spacing:.03em}
.pd-head b::before{content:"";flex:0 0 auto;width:1.4mm;height:1.4mm;background:var(--line2);align-self:center}
.pd-row.ji .pd-head b::before{background:var(--jade-deep)}
.pd-row.xiong .pd-head b::before{background:var(--cinnabar)}
.pd-head span{margin-left:2.8mm;font-size:6.6pt!important;color:var(--muted)!important;letter-spacing:.12em}
.pd-body{min-width:0!important}
.pd-line{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;gap:.4mm 1.6mm!important;
padding:0 0 .6mm!important;border:0!important;font-size:8.6pt!important;line-height:1.85!important;color:var(--ink2)!important}
.pd-k{font-size:6.3pt!important;color:var(--faint)!important;letter-spacing:.1em;font-weight:700}
.pd-v{margin-right:2.4mm;font-weight:600!important;color:var(--ink)!important}
.pd-bad b{color:var(--cinnabar)!important;font-weight:700;border-bottom:1pt solid var(--cinnabar);
padding-bottom:.3mm}

/* 定义清单：无框条目 */
.def-list{display:block!important;margin:2.8mm 0 5mm!important;padding:0!important;border:0!important;
border-top:1.2pt solid var(--ink)!important;border-bottom:1pt solid var(--line2)!important;
border-radius:0!important;background:#fff!important;overflow:visible!important;box-shadow:none!important}
.def-row,.def-list.bound .def-row{display:grid!important;grid-template-columns:auto minmax(0,1fr)!important;
gap:4mm!important;align-items:baseline!important;margin:0!important;padding:2.8mm 0!important;
border:0!important;border-bottom:.5pt solid var(--line)!important;border-left:0!important;
border-radius:0!important;background:#fff!important;box-shadow:none!important}
.def-row:last-child,.def-list.bound .def-row:last-child{border-bottom:0!important}
.def-k{display:inline-block!important;min-width:16mm!important;margin:0!important;padding:0!important;
background:none!important;color:var(--muted)!important;font-size:6.6pt!important;font-weight:700!important;
letter-spacing:.12em!important;line-height:1.8!important;text-align:left!important;white-space:nowrap!important}
.def-list.bound .def-k{color:var(--cinnabar)!important}
.def-v{padding:0!important;font-size:9pt!important;line-height:1.86!important;color:var(--ink2)!important;overflow-wrap:anywhere}
.def-row:has(.def-k.dot){grid-template-columns:5mm minmax(0,1fr)!important;gap:1.8mm!important;
margin-left:0!important;padding:1.6mm 0 1.6mm 6mm!important;background:#fff!important}
.def-k.dot{min-width:0!important;background:none!important;color:var(--fox-deep)!important;
font-size:9pt!important;text-align:center!important}

/* 状态清单：细线列表 */
.st-list{display:block!important;margin:2.8mm 0 5mm!important;padding:0!important;border:0!important;
border-top:1.2pt solid var(--ink)!important;border-bottom:1pt solid var(--line2)!important;
border-radius:0!important;background:#fff!important;overflow:visible!important}
.st-row,.st-list .st-row{display:grid!important;grid-template-columns:7mm minmax(0,1fr)!important;
gap:3mm!important;align-items:start!important;padding:2.8mm 0!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;border-left:0!important;border-radius:0!important;
background:#fff!important;box-shadow:none!important;color:var(--ink2)!important}
.st-row:last-child{border-bottom:0!important}
.st-row.warn,.st-list .st-row.warn,.st-row.bad{background:#fff!important;border:0!important;
border-bottom:.5pt solid var(--line)!important}
.st-row p{margin:0!important;font-size:8.9pt!important;line-height:1.86!important;color:var(--ink2)!important}
.st-row p b:first-child{display:inline-flex!important;align-items:center!important;gap:1.4mm;width:auto!important;
margin:0 1.6mm 0 0!important;padding:0!important;border-radius:0!important;background:none!important;
font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;letter-spacing:.02em;
line-height:1.6!important;color:var(--ink)!important}
.st-row p b:first-child::before{content:"";width:1.4mm!important;height:1.4mm!important;background:var(--stc);display:inline-block}
.st-row p b:not(:first-child){font-family:var(--serif)!important;font-size:9.4pt!important;color:var(--ink)!important;margin:0}

/* 八字四柱表：去卡化，改竖排古法 */
.tb-rcs.tb-pillars{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;
gap:0 7mm!important;background:#fff!important;border:0!important;
border-top:1.2pt solid var(--ink)!important;border-bottom:1pt solid var(--line2)!important}
.tb-rcs.tb-pillars .rcp,.rcp{display:flex!important;flex-direction:column!important;min-width:0!important;
position:relative!important;padding:3.2mm 0 3.4mm!important;background:#fff!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;border-radius:0!important;box-shadow:none!important;overflow:visible!important}
.tb-rcs.tb-pillars .rcp:nth-child(3){background:#fff!important;border-color:transparent!important;
border-bottom:.5pt solid var(--line)!important}
.rcp::before{display:none!important}
.rcp-top{display:flex!important;align-items:baseline!important;gap:1.6mm!important;background:#fff!important;
padding:0 0 1.4mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important}
.rcp-no{font-family:var(--num)!important;font-size:6.2pt!important;color:var(--faint)!important;
opacity:1!important;font-weight:600!important;line-height:1.5}
.rcp-name{font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;
color:var(--ink)!important;letter-spacing:.06em;line-height:1.4}
.rcp:nth-child(3) .rcp-name{color:var(--fox-deep)!important}
.rcp-ss{margin-left:auto!important;padding:0!important;border:0!important;background:none!important;
color:var(--muted)!important;font-size:6.5pt!important;font-weight:700!important;letter-spacing:.08em;white-space:nowrap}
.rcp-hero{display:flex!important;flex-direction:column!important;align-items:center!important;
gap:1.6mm!important;padding:3mm 0 2.4mm!important}
.rcp-char{display:flex!important;flex-direction:column!important;align-items:center!important;gap:.4mm!important;
padding:0!important;border:0!important;background:none!important;box-shadow:none!important;border-radius:0!important}
.rcp-char i{display:none!important}
.rcp-char b{font-family:var(--serif)!important;font-size:24pt!important;font-weight:700!important;
line-height:1.05!important;color:var(--wxc,var(--ink))!important}
.rcp-rows{display:flex!important;flex-direction:column!important;padding:0!important}
.rcp-row{display:grid!important;grid-template-columns:13mm minmax(0,1fr)!important;gap:1.8mm!important;
align-items:baseline!important;padding:1.3mm 0!important;border-top:.5pt dotted var(--line2)!important}
.rcp-row i{font-style:normal!important;font-size:6.3pt!important;font-weight:700!important;
color:var(--muted)!important;letter-spacing:.04em!important;line-height:1.7;white-space:nowrap!important}
.rcp-row span{font-size:8.2pt!important;font-weight:500!important;color:var(--ink2)!important;
line-height:1.7!important;text-align:right!important;overflow-wrap:anywhere}
.rcp-row .sz-cang{color:var(--wxc,var(--ink))!important}

/* 盘面外框：统一成细线图版，脚注去胶囊 */
figure.pan-card{margin:2.8mm 0 5mm!important;border:0!important;border-top:1.2pt solid var(--ink)!important;
border-bottom:1pt solid var(--line2)!important;border-radius:0!important;background:#fff!important;
box-shadow:none!important;overflow:hidden!important}
figure.pan-card .pan-cap{padding:2.6mm 0 2mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
background:none!important;font-family:var(--serif)!important;font-size:10.6pt!important;font-weight:700!important;
letter-spacing:.06em!important;color:var(--ink)!important}
figure.pan-card .pan-cap::before{content:"";display:inline-block;width:1.5mm;height:1.5mm;margin-right:2mm;
background:var(--fox-deep);vertical-align:1px}
figure.pan-card .pan-foot{display:block!important;padding:2.4mm 0!important;border:0!important;
border-top:.5pt solid var(--line)!important;background:none!important;line-height:1.95!important}
figure.pan-card .pan-foot span{display:inline!important;padding:0!important;border:0!important;
background:none!important;font-size:7.2pt!important;color:var(--muted)!important;line-height:1.8!important}
figure.pan-card .pan-foot span+span::before{content:"·";margin:0 2mm;color:var(--line2)}

/* 评分卡：去彩色边框与底块 */
.fc-grid.fc-metric>.fc{padding:3.2mm 0 3.4mm!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;border-radius:0!important;background:#fff!important;box-shadow:none!important}
.fc-grid.fc-metric>.fc header{background:none!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;padding:0 0 1.4mm!important}
.fc-grid.fc-metric .fc-body{display:grid!important;grid-template-columns:minmax(0,1fr)!important;
grid-template-areas:"algo" "score" "result"!important;gap:0!important;padding:0!important}
.fc-grid.fc-metric .fc-f-algo,.fc-grid.fc-metric .fc-f-score,.fc-grid.fc-metric .fc-f-result{
grid-area:auto!important;display:grid!important;grid-template-columns:14mm minmax(0,1fr)!important;
align-items:baseline!important;column-gap:3mm!important;margin:0!important;padding:1.6mm 0!important;
border:0!important;border-bottom:.5pt dotted var(--line2)!important;border-radius:0!important;
background:#fff!important;box-shadow:none!important;font-size:8.7pt!important;line-height:1.75!important;
color:var(--ink2)!important}
.fc-grid.fc-metric .fc-f i::before{display:none!important}
.fc-grid.fc-metric .fc-f-result{border-bottom:0!important}
.fc-grid.fc-metric .fc-f-algo::before,.fc-grid.fc-metric .fc-f-score::before,
.fc-grid.fc-metric .fc-f-result::before{display:none!important}
.fc-grid.fc-metric .fc-f i{min-width:0!important;padding:0!important;background:none!important;
color:var(--muted)!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.12em!important;
text-align:left!important}
.fc-grid.fc-metric .fc-f span{font-size:8.7pt!important;color:var(--ink2)!important;line-height:1.75!important}
.fc-grid.fc-metric .fc-f-score span b,.fc-grid.fc-metric .fc-f-result span b{
font-family:var(--serif)!important;font-size:11pt!important;font-weight:700!important;
color:var(--ink)!important;margin-right:1mm}

/* 评分条：细线表格 */
.sb-list{margin:2.8mm 0 5mm!important;padding:0!important;border:0!important;
border-top:1.2pt solid var(--ink)!important;border-bottom:1pt solid var(--line2)!important;
background:#fff!important}
.sb-row{padding:2.6mm 0!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
border-radius:0!important;background:#fff!important;box-shadow:none!important}
.sb-row:last-child{border-bottom:0!important}
.sb-name{font-family:var(--serif)!important;font-size:9.6pt!important;font-weight:700!important;color:var(--ink)!important}
.sb-num{font-family:var(--num)!important;font-size:8.4pt!important;color:var(--muted)!important}
.sb-track{height:1.2mm!important;margin-top:1.8mm!important;border-radius:0!important;background:var(--line)!important}
.sb-fill{border-radius:0!important}
.sb-row p{font-size:8.5pt!important;line-height:1.8!important;color:var(--ink2)!important}
.sb-row.total{display:grid!important;grid-template-columns:minmax(0,1fr) 24mm 18mm!important;
align-items:baseline!important;gap:3mm!important;padding:2.8mm 0!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;border-radius:0!important;background:#fff!important;
box-shadow:none!important;overflow:visible!important}
.sb-row.total:last-child{border-bottom:0!important}
.sb-row.total .sb-name{font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;color:var(--ink)!important}
.sb-row.total .sb-num{font-family:var(--num)!important;font-size:8.2pt!important;color:var(--faint)!important;text-align:right}
.sb-row.total .sb-num::before{content:"满分 ";font-family:var(--sans);font-size:6pt;letter-spacing:.1em;color:var(--faint)}
.sb-row.total p{display:flex!important;align-items:baseline!important;justify-content:flex-end!important;
gap:1.4mm!important;flex:0 0 auto!important;width:auto!important;margin:0!important;padding:0!important;
font-family:var(--sans)!important;font-size:6pt!important;line-height:1.4!important;color:var(--faint)!important}
.sb-row.total p::before{content:"得分";font-family:var(--sans);font-size:6pt;letter-spacing:.1em;color:var(--faint)}
.sb-row.total p b{font-family:var(--serif)!important;font-size:11.4pt!important;font-weight:700!important;color:var(--ink)!important}

/* 用神路径：细线表格 */
.tb-rks{display:flex!important;flex-direction:column!important;gap:0!important;margin:2.8mm 0 5mm!important;
border-top:1.2pt solid var(--ink)!important;border-bottom:1pt solid var(--line2)!important;background:#fff!important}
.tb-rk{display:grid!important;grid-template-columns:11mm 23mm minmax(0,1fr)!important;gap:3mm!important;
align-items:baseline!important;padding:2.8mm 0!important;background:#fff!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;border-radius:0!important;box-shadow:none!important}
.tb-rk:last-child{border-bottom:0!important}
.tb-rk-no{font-family:var(--num)!important;font-size:8pt!important;font-weight:700!important;
letter-spacing:.06em!important;color:var(--fox-deep)!important;white-space:nowrap}
.tb-rk-where{font-family:var(--serif)!important;font-size:12pt!important;font-weight:600!important;color:var(--ink)!important}
.tb-rk-meta{gap:.8mm 4mm!important}
.tb-rk-meta span{font-size:8pt!important;color:var(--ink2)!important;line-height:1.75!important}
.tb-rk-meta i{font-size:6.2pt!important;color:var(--faint)!important;letter-spacing:.08em;margin-right:1.2mm}

/* 引文与结论卡：去盒子与色块 */
blockquote.quote{margin:3.2mm 0 4.6mm!important;padding:2.4mm 0 2.4mm 4.4mm!important;border:0!important;
border-left:1.4pt solid var(--fox-deep)!important;border-radius:0!important;background:transparent!important;
box-shadow:none!important}
blockquote.quote p{font-family:var(--serif)!important;font-size:9.6pt!important;line-height:1.95!important;color:var(--ink2)!important}
blockquote.quote cite{margin-top:1.6mm!important;font-size:7pt!important;letter-spacing:.06em;color:var(--faint)!important}
.verdict-card{margin:3mm 0 5mm!important;border:0!important;border-top:1.2pt solid var(--ink)!important;
border-bottom:1pt solid var(--line2)!important;border-radius:0!important;background:#fff!important;
box-shadow:none!important;overflow:visible!important}
.vc-head,.vc-head[data-k*="术语"]{padding:2.6mm 0!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;background:#FCFBF8!important}
.vc-head>span,.verdict-card .vc-head>span,.vc-head[data-k*="术语"]>span{display:inline-flex!important;
align-items:center!important;gap:1.2mm!important;margin:0 0 1mm!important;padding:0!important;
background:none!important;color:var(--fox-deep)!important;font-family:var(--sans)!important;
font-size:6.4pt!important;font-weight:700!important;letter-spacing:.14em!important;border-radius:0!important}
.vc-head>span::before{width:1.4mm!important;height:1.4mm!important;background:var(--fox-deep)!important;opacity:1!important}
.vc-head .vc-conclusion,.vc-head[data-k*="术语"] .vc-conclusion{font-family:var(--serif)!important;
font-size:10.4pt!important;font-weight:700!important;line-height:1.85!important;color:var(--ink)!important}
.vc-body{padding:2.6mm 0 1mm!important;background:#fff!important}
.vc-body .source-p.point+.source-p.point{border-top:.5pt dotted var(--line2)!important}

@media screen and (max-width:760px){
.sb-row.total{grid-template-columns:minmax(0,1fr) auto auto!important;gap:2mm!important}
.tb-rk{grid-template-columns:10mm minmax(0,1fr)!important;gap:2.4mm!important}
.tb-rk-meta{grid-column:1 / -1;padding-left:12.4mm}
.imp-list,.imp-head{grid-template-columns:1fr!important}
.imp-head{display:none!important}
.imp-row{grid-template-columns:1fr!important;gap:1.2mm!important;padding:2.8mm 0 2.8mm 9mm!important}
.imp-h,.imp-b .imp-tag,.imp-b p,.imp-b>span:not(.imp-tag){grid-column:1!important}
.imp-row::before{left:0!important;top:2.9mm!important}
.imp-more .imp-row{padding-left:9mm!important}
.tb-rcs,.tb-rcs:not(.tb-rcs-years):not(.tb-pillars),.tb-kv,
.tb-kv:has(> .tb-kv-item:nth-child(4):last-child),
.fc-grid,.fc-grid.fc-metric{grid-template-columns:1fr!important}
.tb-rcs.tb-pillars{grid-template-columns:repeat(2,minmax(0,1fr))!important}
.tb-rc .tb-rc-body{grid-template-columns:1fr 1fr!important}
.tb-vd .tb-rc-body{grid-template-columns:1fr!important}
.palace-detail .pd-row{grid-template-columns:13mm minmax(0,1fr)!important;gap:2.4mm!important}
.def-row,.def-list .def-row,.def-list.bound .def-row{grid-template-columns:1fr!important;gap:1mm!important}
.def-row:has(.def-k.dot){padding-left:0!important}
.st-row,.st-list .st-row{grid-template-columns:6mm minmax(0,1fr)!important;gap:2.4mm!important}
.imp-more .imp-row{grid-template-columns:1fr!important}
}

/* ===== 表格版式 v2：审计底稿式矩阵表 ===== */
/* 重要事项表：四栏矩阵 + 表头 + 状态印章 */
.imp-list{display:flex!important;flex-direction:column!important;gap:0!important;
margin:3mm 0 5.4mm!important;padding:0!important;border:.5pt solid var(--line2)!important;
border-top:1.5pt solid var(--ink)!important;border-bottom:1.2pt solid var(--ink)!important;
border-radius:0!important;background:#fff!important;overflow:hidden!important;box-shadow:none!important;counter-reset:imp}
.imp-overview{padding:3mm 4mm 2.8mm!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
background:#FCFBF8!important}
.imp-head{display:grid!important;grid-template-columns:12mm 46mm 22mm minmax(0,1fr)!important;
align-items:center!important;gap:0 4mm!important;padding:2.2mm 4mm!important;
background:#F6F3EC!important;border-bottom:.6pt solid var(--line2)!important;
font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:700!important;
letter-spacing:.18em!important;color:var(--muted)!important}
.imp-head::before{content:"编号";grid-column:1;grid-row:1;display:block}
.imp-head span:nth-child(1){grid-column:2}
.imp-head span:nth-child(2){grid-column:3}
.imp-head span:nth-child(3){grid-column:4}
.imp-row{grid-template-columns:12mm 46mm 22mm minmax(0,1fr)!important;gap:0 4mm!important;
align-items:start!important;padding:3mm 4mm!important;margin:0!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;border-radius:0!important;background:#fff!important;
box-shadow:none!important;counter-increment:imp}
.imp-list>.imp-row:nth-child(odd){background:#FCFBF8!important}
.imp-row:last-child{border-bottom:0!important}
.imp-row::after{display:none!important}
.imp-row::before{content:counter(imp,decimal-leading-zero)!important;position:static!important;
counter-increment:none!important;grid-column:1;grid-row:1 / span 2;align-self:start;display:block!important;
font-family:var(--num)!important;font-size:8pt!important;font-weight:600!important;
color:var(--fox-deep)!important;letter-spacing:.04em;line-height:1.65!important;padding-top:.3mm}
.imp-h{display:contents!important}
.imp-h b{grid-column:2;grid-row:1;display:block!important;font-family:var(--serif)!important;
font-size:10pt!important;font-weight:700!important;line-height:1.55!important;color:var(--ink)!important}
.imp-h b::before{display:none!important}
.imp-h span{grid-column:2;grid-row:2;display:block!important;margin-top:.5mm!important;
font-size:7.6pt!important;line-height:1.68!important;color:var(--muted)!important;overflow-wrap:anywhere}
.imp-b{display:contents!important}
.imp-b .imp-tag,.imp-tag{grid-column:3;grid-row:1 / span 2;justify-self:start;align-self:start;
display:inline-flex!important;align-items:center!important;gap:1.2mm!important;
height:5.6mm!important;min-width:12mm!important;padding:0 1.8mm!important;margin:0!important;
border:.55pt solid var(--impc)!important;border-radius:0!important;background:var(--imps)!important;
color:var(--impc)!important;box-shadow:none!important;font-family:var(--sans)!important;
font-size:6.2pt!important;font-weight:800!important;letter-spacing:.16em!important;line-height:1!important;
white-space:nowrap!important}
.imp-tag::before{content:"";flex:0 0 auto;width:1.2mm;height:1.2mm;background:var(--impc);display:inline-block}
.imp-row:has(.imp-tag.foxt){--impc:var(--fox-deep)!important;--imps:#FDF4EE!important}
.imp-row:has(.imp-tag.jade){--impc:var(--jade-deep)!important;--imps:#F1F8F5!important}
.imp-row:has(.imp-tag.blue){--impc:#2F5F9E!important;--imps:#EFF4FB!important}
.imp-row:has(.imp-tag.mute){--impc:#8A8478!important;--imps:#F7F5F0!important}
.imp-b p,.imp-b>span:not(.imp-tag){grid-column:4;grid-row:1 / span 2;display:block!important;
align-self:start;min-width:0;margin:0!important;font-size:8.8pt!important;line-height:1.88!important;
color:var(--ink2)!important;overflow-wrap:anywhere}
.imp-more{margin:0 0 5mm!important;border:.5pt solid var(--line2)!important;
border-top:.8pt solid var(--line2)!important;border-radius:0!important;background:#fff!important;overflow:hidden!important}
.imp-more summary{padding:2.8mm 4mm!important;background:#FCFBF8!important;color:var(--ink2)!important;
font-family:var(--sans)!important;font-size:7.2pt!important;font-weight:700!important;letter-spacing:.12em!important}
.imp-more .imp-list{margin:0!important;border:0!important;border-radius:0!important;background:#fff!important}
.imp-more .imp-row{grid-template-columns:12mm 46mm 22mm minmax(0,1fr)!important;padding:3mm 4mm!important;
background:#fff!important}

/* 记录卡 → 行式矩阵表：宫位 / 项目为行首，字段为列 */
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars){display:flex!important;flex-direction:column!important;
flex-wrap:nowrap!important;align-items:flex-start!important;
gap:0!important;margin:3mm 0 5.4mm!important;border:.5pt solid var(--line2)!important;
border-top:1.5pt solid var(--ink)!important;border-bottom:1.2pt solid var(--ink)!important;
border-radius:0!important;background:#fff!important;overflow:hidden!important;counter-reset:rci}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars)>.tb-rc{display:grid!important;
grid-template-columns:34mm minmax(0,1fr)!important;align-items:stretch!important;gap:0!important;
align-self:flex-start!important;width:100%!important;height:auto!important;
padding:0!important;margin:0!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
border-radius:0!important;background:#fff!important;box-shadow:none!important;counter-increment:rci;overflow:visible!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars)>.tb-rc:nth-child(even){background:#FCFBF8!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars)>.tb-rc:last-child{border-bottom:0!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars) .tb-rc-k{display:flex!important;flex-direction:column!important;
align-items:flex-start!important;justify-content:flex-start!important;gap:1mm!important;margin:0!important;
padding:3.4mm 4mm!important;border:0!important;border-right:.5pt solid var(--line)!important;
background:transparent!important;font-family:var(--serif)!important;font-size:10.8pt!important;
font-weight:700!important;color:var(--ink)!important;line-height:1.45!important;letter-spacing:.03em}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars) .tb-rc-k::before{content:counter(rci,decimal-leading-zero)!important;
flex:0 0 auto!important;width:auto!important;height:auto!important;background:none!important;border:0!important;
box-shadow:none!important;font-family:var(--num)!important;font-size:6.4pt!important;font-weight:600!important;
color:var(--fox-deep)!important;letter-spacing:.08em;line-height:1.4!important;align-self:flex-start!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars) .tb-rc-k::after{display:none!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars) .tb-rc-k b{font:inherit!important;color:inherit!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars) .tb-rc-body{display:grid!important;
grid-template-columns:repeat(auto-fit,minmax(22mm,1fr))!important;gap:0!important;
align-items:stretch!important;padding:0!important;margin:0!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars) .tb-rc-body span{display:flex!important;
flex-direction:column!important;gap:.4mm!important;min-width:0!important;padding:2.6mm 2.4mm!important;
border:0!important;border-right:.5pt solid var(--line)!important;border-radius:0!important;
background:transparent!important;font-size:8.5pt!important;font-weight:500!important;
color:var(--ink)!important;line-height:1.65!important;overflow-wrap:anywhere}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars) .tb-rc-body span:last-child{border-right:0!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars) .tb-rc-body span b{font-weight:700;color:var(--ink)!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars) .tb-rc-body i{display:block!important;margin:0!important;
font-style:normal!important;font-size:5.9pt!important;font-weight:700!important;letter-spacing:.04em;
color:var(--muted)!important;opacity:1!important;line-height:1.45!important}

/* 键值信息 → 参数表：项目 / 取值 / 备注 */
.tb-kv{display:flex!important;flex-direction:column!important;gap:0!important;margin:3mm 0 5.4mm!important;
border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;
border-bottom:1.2pt solid var(--ink)!important;border-radius:0!important;background:#fff!important;
overflow:hidden!important;counter-reset:none}
.tb-kv-item{display:grid!important;grid-template-columns:40mm minmax(0,1.25fr) minmax(0,1fr)!important;
align-items:baseline!important;gap:4mm!important;padding:2.8mm 4mm!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;border-radius:0!important;background:#fff!important;
box-shadow:none!important;counter-increment:none;overflow:visible!important}
.tb-kv-item:nth-child(even){background:#FCFBF8!important}
.tb-kv-item:last-child{border-bottom:0!important}
.tb-kv-item::after{display:none!important}
.tb-kv-item i{grid-column:1;align-self:start;display:block!important;padding:0!important;border:0!important;
background:none!important;color:var(--muted)!important;font-style:normal!important;
font-size:6.8pt!important;font-weight:700!important;letter-spacing:.14em;line-height:1.8!important;padding-top:.3mm!important}
.tb-kv-item b{grid-column:2;display:block!important;padding:0!important;font-family:var(--serif)!important;
font-size:9.8pt!important;font-weight:600!important;color:var(--ink)!important;line-height:1.7!important}
.tb-kv-item:not(:has(.tb-kv-note)) b{grid-column:2 / -1!important}
.tb-kv-note{grid-column:3;display:block!important;margin:0!important;padding:0 0 0 4mm!important;
border:0!important;border-left:.5pt dotted var(--line2)!important;font-size:7.6pt!important;
color:var(--muted)!important;line-height:1.75!important}

/* 字段卡 → 多栏细线表：表头底带 + 字段行对齐 */
.fc-grid,.fc-grid.fc-metric{display:grid!important;gap:0!important;
grid-template-columns:repeat(auto-fit,minmax(60mm,1fr))!important;margin:3mm 0 5.4mm!important;
border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;
border-bottom:1.2pt solid var(--ink)!important;border-radius:0!important;background:#fff!important;
overflow:hidden!important;counter-reset:fci}
.fc,.fc-grid>.fc,.fc-grid.fc-metric>.fc{display:flex!important;flex-direction:column!important;
min-width:0!important;padding:0!important;margin:0!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;border-right:.5pt solid var(--line)!important;
border-radius:0!important;background:#fff!important;box-shadow:none!important;overflow:visible!important;counter-increment:fci}
.fc header,.fc-grid.fc-metric>.fc header{display:flex!important;align-items:baseline!important;gap:2mm!important;
margin:0!important;padding:2.8mm 4mm 2.2mm!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;background:#F6F3EC!important}
.fc header::before{content:""!important;flex:0 0 auto!important;width:1.5mm!important;height:1.5mm!important;
background:var(--fox-deep)!important;border-radius:0!important;box-shadow:none!important;align-self:center}
.fc header b{font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:700!important;
line-height:1.5!important;color:var(--ink)!important;letter-spacing:.03em}
.fc header::after{content:counter(fci,decimal-leading-zero)!important;margin-left:auto!important;
flex:0 0 auto!important;font-family:var(--num)!important;font-size:6.4pt!important;font-weight:600!important;
color:var(--fox-deep)!important;opacity:.75!important;letter-spacing:.06em}
.fc-body{display:grid!important;gap:0!important;flex:1 1 auto;padding:0 4mm 1.6mm!important}
.fc-f{display:grid!important;grid-template-columns:17mm minmax(0,1fr)!important;
column-gap:3mm!important;align-items:baseline!important;margin:0!important;padding:1.8mm 0!important;
border:0!important;border-bottom:.5pt dotted var(--line2)!important}
.fc-f:last-child{border-bottom:0!important}
.fc-f i{display:inline!important;min-width:0!important;padding:0!important;background:none!important;
color:var(--muted)!important;font-style:normal!important;font-size:6.3pt!important;font-weight:700!important;
letter-spacing:.1em;line-height:1.8;text-align:left!important;white-space:normal!important}
.fc-f span{font-size:8.8pt!important;line-height:1.78!important;color:var(--ink2)!important;overflow-wrap:anywhere}
.fc-f span b{font-size:9pt!important;color:var(--ink)!important;font-weight:700}
.fc-grid.fc-metric .fc-body{grid-template-columns:1fr!important;
grid-template-areas:"algo" "score" "result"!important;padding:0 4mm 1.6mm!important}
.fc-grid.fc-metric .fc-f-algo,.fc-grid.fc-metric .fc-f-score,.fc-grid.fc-metric .fc-f-result{
grid-area:auto!important;display:grid!important;grid-template-columns:17mm minmax(0,1fr)!important;
align-items:baseline!important;column-gap:3mm!important;margin:0!important;padding:1.8mm 0!important;
border:0!important;border-bottom:.5pt dotted var(--line2)!important;border-radius:0!important;
background:#fff!important;box-shadow:none!important;font-size:8.7pt!important;
line-height:1.75!important;color:var(--ink2)!important}
.fc-grid.fc-metric .fc-f-result{border-bottom:0!important}
.fc-grid.fc-metric .fc-f i::before{display:none!important}

/* 九宫明细 → 宫位行表：左宫位栏 + 右字段区 */
.palace-detail{margin:3mm 0 5.4mm!important;border:.5pt solid var(--line2)!important;
border-top:1.5pt solid var(--ink)!important;border-bottom:1.2pt solid var(--ink)!important;
border-radius:0!important;background:#fff!important;overflow:hidden!important}
.pd-row{display:grid!important;grid-template-columns:20mm minmax(0,1fr)!important;gap:0!important;
align-items:stretch!important;padding:0!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;background:#fff!important}
.pd-row:nth-child(even){background:#FCFBF8!important}
.pd-row:last-child{border-bottom:0!important}
.pd-head{display:flex!important;flex-direction:column!important;justify-content:center!important;
gap:1mm!important;padding:3mm 3mm 3mm 4mm!important;border:0!important;
border-right:.5pt solid var(--line)!important;background:rgba(250,248,242,.55)!important}
.pd-head b{display:flex!important;align-items:baseline!important;gap:1.4mm;
font-family:var(--serif)!important;font-size:12pt!important;font-weight:700!important;
color:var(--ink)!important;letter-spacing:.03em}
.pd-head b::before{content:"";flex:0 0 auto;width:1.4mm;height:1.4mm;background:var(--line2);align-self:center}
.pd-row.ji .pd-head b::before{background:var(--jade-deep)}
.pd-row.xiong .pd-head b::before{background:var(--cinnabar)}
.pd-head span{margin-left:2.8mm;font-size:6.8pt!important;color:var(--muted)!important;letter-spacing:.12em}
.pd-body{min-width:0!important;display:flex!important;flex-direction:column!important;
justify-content:center!important;gap:.6mm!important;padding:2.8mm 4mm!important}
.pd-line{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;
gap:.4mm 1.8mm!important;padding:0!important;border:0!important;font-size:8.6pt!important;
line-height:1.85!important;color:var(--ink2)!important}
.pd-k{display:inline-block;font-size:6.3pt!important;color:var(--faint)!important;
letter-spacing:.12em;font-weight:700}
.pd-v{margin-right:2.6mm;font-weight:600!important;color:var(--ink)!important}
.pd-bad b{color:var(--cinnabar)!important;font-weight:700;border-bottom:1pt solid var(--cinnabar);padding-bottom:.3mm}

/* 定义清单 → 左栏行表 */
.def-list{display:flex!important;flex-direction:column!important;gap:0!important;
margin:3mm 0 5.4mm!important;padding:0!important;border:.5pt solid var(--line2)!important;
border-top:1.5pt solid var(--ink)!important;border-bottom:1.2pt solid var(--ink)!important;
border-radius:0!important;background:#fff!important;overflow:hidden!important;box-shadow:none!important}
.def-row,.def-list.bound .def-row{display:grid!important;grid-template-columns:38mm minmax(0,1fr)!important;
gap:0!important;align-items:stretch!important;margin:0!important;padding:0!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;border-radius:0!important;background:#fff!important;box-shadow:none!important}
.def-row:nth-child(even){background:#FCFBF8!important}
.def-row:last-child,.def-list.bound .def-row:last-child{border-bottom:0!important}
.def-k{display:block!important;min-width:0!important;margin:0!important;padding:2.8mm 4mm!important;
border:0!important;border-right:.5pt solid var(--line)!important;background:rgba(250,248,242,.5)!important;
color:var(--ink2)!important;font-size:7pt!important;font-weight:700!important;letter-spacing:.08em!important;
line-height:1.78!important;text-align:left!important;white-space:normal!important}
.def-list.bound .def-k{color:var(--cinnabar)!important}
.def-v{padding:2.8mm 4mm!important;font-size:9pt!important;line-height:1.86!important;
color:var(--ink2)!important;overflow-wrap:anywhere}
.def-row:has(.def-k.dot){grid-template-columns:11mm minmax(0,1fr)!important;gap:0!important;
margin-left:0!important;padding:0!important;background:#fff!important}
.def-k.dot{min-width:0!important;padding:2.8mm 2mm!important;text-align:center!important;
border-right:.5pt solid var(--line)!important;background:rgba(250,248,242,.5)!important;
color:var(--fox-deep)!important;font-size:9pt!important}

/* 状态清单 → 图标列行表 */
.st-list{display:flex!important;flex-direction:column!important;margin:3mm 0 5.4mm!important;
padding:0!important;border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;
border-bottom:1.2pt solid var(--ink)!important;border-radius:0!important;background:#fff!important;overflow:hidden!important}
.st-row,.st-list .st-row{display:grid!important;grid-template-columns:10mm minmax(0,1fr)!important;
gap:0!important;align-items:stretch!important;padding:0!important;border:0!important;
border-bottom:.5pt solid var(--line)!important;border-radius:0!important;background:#fff!important;box-shadow:none!important}
.st-row:nth-child(even){background:#FCFBF8!important}
.st-row:last-child{border-bottom:0!important}
.st-row.warn,.st-list .st-row.warn,.st-row.bad{background:#fff!important;border:0!important;
border-bottom:.5pt solid var(--line)!important}
.st-row .st-i{margin:3mm auto 0!important;width:5.4mm!important;height:5.4mm!important;
display:inline-flex!important;align-items:center!important;justify-content:center!important;
border-radius:0!important;box-shadow:none!important;font-size:7pt!important;align-self:start!important}
.st-row p{margin:0!important;padding:2.8mm 4mm 2.8mm 0!important;font-size:8.9pt!important;
line-height:1.86!important;color:var(--ink2)!important}
.st-row p b:first-child{display:inline-flex!important;align-items:center!important;gap:1.4mm;width:auto!important;
margin:0 1.6mm 0 0!important;padding:0!important;border-radius:0!important;background:none!important;
font-family:var(--serif)!important;font-size:9.8pt!important;font-weight:700!important;
letter-spacing:.02em;line-height:1.6!important;color:var(--ink)!important}
.st-row p b:first-child::before{content:"";width:1.4mm!important;height:1.4mm!important;background:var(--stc);display:inline-block}
.st-row p b:not(:first-child){font-family:var(--serif)!important;font-size:9.4pt!important;
color:var(--ink)!important;margin:0}

/* 记录条 → 行表 */
.rec-list{display:flex!important;flex-direction:column!important;margin:3mm 0 5.4mm!important;
border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;
border-bottom:1.2pt solid var(--ink)!important;border-radius:0!important;background:#fff!important;overflow:hidden!important;counter-reset:reci}
.rec{display:grid!important;grid-template-columns:36mm minmax(0,1fr)!important;gap:0!important;
padding:0!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
background:#fff!important;box-shadow:none!important;counter-increment:reci}
.rec:nth-child(even){background:#FCFBF8!important}
.rec:last-child{border-bottom:0!important}
.rec header{display:flex!important;flex-direction:column!important;justify-content:flex-start!important;
gap:1mm!important;padding:3.4mm 4mm!important;border:0!important;border-right:.5pt solid var(--line)!important;
background:rgba(250,248,242,.5)!important}
.rec header b{font-family:var(--serif)!important;font-size:10.8pt!important;font-weight:700!important;
color:var(--ink)!important;line-height:1.45!important}
.rec-body{display:flex!important;flex-direction:column!important;padding:0!important;background:transparent!important}
.rec-f{display:grid!important;grid-template-columns:22mm minmax(0,1fr)!important;gap:3mm!important;
align-items:baseline!important;margin:0!important;padding:1.7mm 4mm!important;border:0!important;
border-bottom:.5pt dotted var(--line2)!important;background:transparent!important}
.rec-f:last-child{border-bottom:0!important}
.rec-f i{font-style:normal!important;font-size:6.3pt!important;font-weight:700!important;
letter-spacing:.1em;color:var(--muted)!important;line-height:1.8!important}
.rec-f span{font-size:8.8pt!important;line-height:1.8!important;color:var(--ink2)!important;overflow-wrap:anywhere}

@media screen and (max-width:760px){
.imp-head{display:none!important}
.imp-row{display:grid!important;grid-template-columns:9mm minmax(0,1fr) auto!important;
gap:1mm 2.4mm!important;padding:3mm!important}
.imp-row::before{grid-column:1!important;grid-row:1 / span 3!important;font-size:7.4pt!important;padding-top:.5mm!important}
.imp-row>.imp-h{display:contents!important}
.imp-row .imp-h b{grid-column:2!important;grid-row:1!important}
.imp-row .imp-h span{grid-column:2 / span 2!important;grid-row:2!important}
.imp-row .imp-b .imp-tag,.imp-row .imp-tag{grid-column:3!important;grid-row:1!important;
align-self:center!important;min-width:0!important;height:5mm!important;padding:0 1.4mm!important}
.imp-row .imp-b p,.imp-row .imp-b>span:not(.imp-tag){grid-column:2 / span 2!important;grid-row:3!important}
.imp-more .imp-row{grid-template-columns:9mm minmax(0,1fr) auto!important;padding:3mm!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars)>.tb-rc{grid-template-columns:1fr!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars) .tb-rc-k{border-right:0!important;
border-bottom:.5pt solid var(--line)!important;padding:3mm 3.4mm!important;flex-direction:row!important;
align-items:baseline!important;gap:2mm!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars) .tb-rc-body{grid-template-columns:1fr 1fr!important}
.tb-rcs:not(.tb-rcs-years):not(.tb-pillars) .tb-rc-body span{padding:2.4mm 3mm!important}
.tb-kv-item{grid-template-columns:1fr!important;gap:.8mm!important;padding:2.8mm 3.4mm!important}
.tb-kv-item i,.tb-kv-item b,.tb-kv-note,.tb-kv-item:not(:has(.tb-kv-note)) b{grid-column:1!important}
.tb-kv-note{padding:1mm 0 0!important;border-left:0!important;border-top:.5pt dotted var(--line2)!important}
.fc-grid,.fc-grid.fc-metric{grid-template-columns:1fr!important}
.fc,.fc-grid>.fc,.fc-grid.fc-metric>.fc{border-right:0!important}
.palace-detail .pd-row{grid-template-columns:15mm minmax(0,1fr)!important}
.pd-head{padding:2.8mm 2mm 2.8mm 3mm!important}
.pd-body{padding:2.6mm 3mm!important}
.def-row,.def-list .def-row,.def-list.bound .def-row{grid-template-columns:1fr!important}
.def-k{border-right:0!important;border-bottom:.5pt dotted var(--line2)!important;
padding:2.4mm 3.4mm 1.6mm!important}
.def-v{padding:1.8mm 3.4mm 2.6mm!important}
.def-row:has(.def-k.dot){grid-template-columns:11mm minmax(0,1fr)!important}
.def-row:has(.def-k.dot) .def-k{border-bottom:0!important;border-right:.5pt solid var(--line)!important;
padding:2.8mm 2mm!important}
.st-row,.st-list .st-row{grid-template-columns:9mm minmax(0,1fr)!important}
.rec{grid-template-columns:1fr!important}
.rec header{border-right:0!important;border-bottom:.5pt solid var(--line)!important;padding:2.8mm 3.4mm!important;
flex-direction:row!important;align-items:baseline!important}
.rec-f{grid-template-columns:18mm minmax(0,1fr)!important;padding:1.7mm 3.4mm!important}
}

/* ===== 神煞云 / 判定表 → 矩阵表 ===== */
.tb-ss{display:flex!important;flex-direction:column!important;gap:0!important;margin:0 0 5mm!important;
border:.5pt solid var(--line2)!important;border-top:1.5pt solid var(--ink)!important;
border-bottom:1.2pt solid var(--ink)!important;border-radius:0!important;background:#fff!important;overflow:hidden!important}
.tb-ss-grp{display:grid!important;grid-template-columns:30mm minmax(0,1fr)!important;gap:0!important;
align-items:stretch!important;border:0!important;border-bottom:.5pt solid var(--line)!important}
.tb-ss-grp:last-child{border-bottom:0!important}
.tb-ss-grp.no-cat{grid-template-columns:minmax(0,1fr)!important}
.tb-ss-cat{display:flex!important;flex-direction:column!important;align-items:flex-start!important;
justify-content:center!important;gap:1.2mm!important;padding:3mm 4mm!important;border:0!important;
border-right:.5pt solid var(--line)!important;background:#FCFBF8!important;font-family:var(--serif)!important;
font-size:10pt!important;font-weight:700!important;color:var(--ink)!important;text-align:left!important;line-height:1.5!important}
.tb-ss-cat::before{content:"";width:1.4mm;height:1.4mm;background:var(--fox-deep);display:block}
.tb-ss-list{display:flex!important;flex-direction:column!important;gap:0!important;padding:0!important;
border:0!important;background:#fff!important}
.tb-ss-item{display:grid!important;grid-template-columns:5mm 30mm minmax(0,1fr)!important;
gap:0 3mm!important;align-items:baseline!important;padding:2.6mm 4mm!important;border:0!important;
border-bottom:.5pt dotted var(--line2)!important;border-radius:0!important;background:transparent!important;
box-shadow:none!important}
.tb-ss-item:last-child{border-bottom:0!important}
.tb-ss-item.ji,.tb-ss-item.xiong,.tb-ss-item.zhong{box-shadow:none!important}
.tb-ss-item>i{width:1.6mm!important;height:1.6mm!important;border-radius:0!important;
background:var(--fox-deep)!important;align-self:center!important;justify-self:center!important}
.tb-ss-item.ji>i{background:var(--jade-deep)!important}
.tb-ss-item.xiong>i{background:var(--cinnabar)!important}
.tb-ss-name{font-family:var(--serif)!important;font-size:10pt!important;font-weight:700!important;
color:var(--ink)!important;line-height:1.55!important}
.tb-ss-meta{display:flex!important;flex-wrap:wrap!important;align-items:baseline!important;gap:.4mm 4mm!important}
.tb-ss-meta span{font-size:7.8pt!important;color:var(--ink2)!important;line-height:1.75!important}
.tb-ss-meta i{width:auto!important;height:auto!important;border-radius:0!important;background:none!important;
font-style:normal!important;font-size:6.2pt!important;font-weight:700!important;letter-spacing:.08em;
color:var(--faint)!important;margin-right:1mm!important}
.tb-ss-pos{flex:0 0 auto!important;display:inline-block!important;padding:.1mm 1.6mm!important;
border:.5pt solid var(--line2)!important;border-radius:0!important;background:rgba(250,248,242,.6)!important;
font-style:normal!important;font-size:6.8pt!important;font-weight:700!important;color:var(--ink2)!important;
letter-spacing:.04em!important;line-height:1.7!important}

.tb-vds{display:flex!important;flex-direction:column!important;gap:0!important;flex-wrap:nowrap!important;
align-items:stretch!important;margin:0 0 5mm!important;border:.5pt solid var(--line2)!important;
border-top:1.5pt solid var(--ink)!important;border-bottom:1.2pt solid var(--ink)!important;
border-radius:0!important;background:#fff!important;overflow:hidden!important}
.tb-vd{--vdc:var(--fox-deep);--vds:#FDF4EE;display:grid!important;
grid-template-columns:34mm 24mm minmax(0,1fr)!important;align-items:stretch!important;gap:0!important;
padding:0!important;margin:0!important;border:0!important;border-bottom:.5pt solid var(--line)!important;
border-radius:0!important;background:#fff!important;box-shadow:none!important;overflow:visible!important}
.tb-vd:nth-child(even){background:#FCFBF8!important}
.tb-vd:last-child{border-bottom:0!important}
.tb-vd.ji{--vdc:var(--jade-deep);--vds:#F1F8F5}
.tb-vd.xiong{--vdc:var(--cinnabar);--vds:#FDF3F0}
.tb-vd.zhong{--vdc:var(--fox-deep);--vds:#FDF4EE}
.tb-vd-h{display:contents!important}
.tb-vd-h b{grid-column:1;display:block!important;padding:3mm 4mm!important;
border-right:.5pt solid var(--line)!important;font-family:var(--serif)!important;
font-size:10.3pt!important;font-weight:700!important;color:var(--ink)!important;line-height:1.55!important}
.tb-vd-badge{grid-column:2;justify-self:start!important;align-self:start!important;display:inline-flex!important;
align-items:center!important;gap:1.2mm!important;height:5.6mm!important;min-width:12mm!important;
max-width:calc(100% - 6mm)!important;margin:3mm 0 0 3mm!important;padding:0 1.8mm!important;
border:.55pt solid var(--vdc)!important;border-radius:0!important;background:var(--vds)!important;
color:var(--vdc)!important;box-shadow:none!important;font-family:var(--sans)!important;
font-size:6.2pt!important;font-weight:800!important;letter-spacing:.14em!important;
line-height:1!important;white-space:nowrap!important}
.tb-vd-badge::before{content:"";width:1.2mm;height:1.2mm;background:var(--vdc);display:inline-block;flex:0 0 auto}
.tb-vd-badge b{font:inherit!important;color:inherit!important;margin:0!important;border:0!important;padding:0!important}
.tb-vd .tb-rc-body{grid-column:3;display:flex!important;flex-wrap:wrap!important;align-items:stretch!important;
gap:0!important;padding:0!important;margin:0!important;min-width:0!important}
.tb-vd .tb-rc-body span{flex:1 1 24mm!important;display:flex!important;flex-direction:column!important;
gap:.4mm!important;min-width:0!important;padding:2.8mm 3.4mm!important;border:0!important;
border-right:.5pt solid var(--line)!important;background:transparent!important;
font-size:8.6pt!important;font-weight:500!important;color:var(--ink)!important;line-height:1.7!important}
.tb-vd .tb-rc-body span:last-child{border-right:0!important}
.tb-vd .tb-rc-body i{display:block!important;margin:0 0 .3mm!important;font-style:normal!important;
font-size:5.9pt!important;font-weight:700!important;letter-spacing:.04em;color:var(--muted)!important}

@media screen and (max-width:760px){
.tb-ss-grp{grid-template-columns:1fr!important}
.tb-ss-cat{border-right:0!important;border-bottom:.5pt solid var(--line)!important;
flex-direction:row!important;align-items:center!important;justify-content:flex-start!important;
padding:2.4mm 3.4mm!important;gap:2mm!important}
.tb-ss-cat::before{flex:0 0 auto}
.tb-ss-item{grid-template-columns:4mm minmax(0,1fr)!important;gap:1mm 2.4mm!important;padding:2.4mm 3.4mm!important}
.tb-ss-name{grid-column:2!important}
.tb-ss-meta{grid-column:2!important}
.tb-vd{grid-template-columns:minmax(0,1fr) auto!important;grid-template-areas:"k badge" "body body"!important}
.tb-vd-h b{grid-column:1!important;grid-row:1!important;min-width:0!important;
border-right:0!important;border-bottom:.5pt solid var(--line)!important;
padding:2.8mm 3.4mm!important;overflow-wrap:anywhere!important}
.tb-vd-badge{grid-column:2!important;grid-row:1!important;margin:2.8mm 3mm 0 0!important;
justify-self:end!important;max-width:44mm!important;white-space:normal!important}
.tb-vd .tb-rc-body{grid-column:1 / -1!important;grid-row:2!important;
width:100%!important;min-width:0!important;overflow:hidden!important}
.tb-vd .tb-rc-body span{flex:1 1 100%!important;width:100%!important;min-width:0!important;
border-right:0!important;border-bottom:.5pt dotted var(--line2)!important;
overflow-wrap:anywhere!important}
}

/* ===== 去粗黑线：封面报头、KPI、盘眼、章节标题、页脚与面板边线统一收敛 ===== */
.page{border-top:0!important}
.bc-masthead{border-bottom:0!important}
.brand-cover .kpi-row{border-top:0!important}
.pan-essence{border-top:0!important}
h2{border-top:0!important;padding-top:0!important}
footer{border-top:.5pt solid var(--line2)!important}
p.stand{border-top:.5pt solid var(--line2)!important}
.ly-str-sum,.mh-srow.key{border-top:.5pt solid var(--line2)!important}

/* ===== 末章合并：免责声明 + 卷末落款同属一节 ===== */
.end-note{margin:8mm 0 6mm!important;padding:0!important;border:0!important;background:transparent!important}
.end-note footer{display:block!important;margin:0 0 9mm!important;padding:0!important;border:0!important;
font-family:var(--sans)!important;font-size:9.4pt!important;line-height:1.95!important;
letter-spacing:.02em!important;color:var(--ink2)!important;max-width:none!important}
.end-note .be-grid{display:grid;grid-template-columns:minmax(0,1fr) 44mm;gap:8mm;align-items:center;
margin:0;padding:0;border:0;page-break-inside:avoid;break-inside:avoid}
.end-note .be-copy{min-width:0;order:1}
.end-note .be-art{order:2;justify-content:flex-end}
@media screen and (max-width:760px){
.end-note .be-grid{grid-template-columns:minmax(0,1fr) 32mm;gap:4mm}
.end-note .be-art img{max-width:32mm}
.end-note .be-title{font-size:14pt}
}
"""


_GRID_FILL_CSS = """<style id="yaohu-grid-fill">
/* 全 20 术灰底缝隙网格防空洞总闸：末行按「子项数 mod 列数」自动补位（any count），避免空单元格露出灰底 */
body .page .artb-ring > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .artb-ring > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .at-gloss > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .bz-lucky > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .bz-lucky > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .bz-rel > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .bz-ws > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .bz-ws-basis > :last-child:nth-child(4n+1){grid-column:span 4!important}
body .page .bz-ws-basis > :last-child:nth-child(4n+2){grid-column:span 3!important}
body .page .bz-ws-basis > :last-child:nth-child(4n+3){grid-column:span 2!important}
body .page .cz-ges > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .cz-sects > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .cz-split > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .cz-stg-grid > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .cz-stg-grid > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .fs-certs-sum > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .fs-certs-sum > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .fs-overlay > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .fs-overlay > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .fs-sects > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .fs-stg-grid > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .fs-stg-grid > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .fs-td-grid > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .fs-td-grid > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .fs-xk-grid > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .fs-xk-grid > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .fs-you > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .fs-you > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .g5-grid > :last-child:nth-child(5n+1){grid-column:span 5!important}
body .page .g5-grid > :last-child:nth-child(5n+2){grid-column:span 4!important}
body .page .g5-grid > :last-child:nth-child(5n+3){grid-column:span 3!important}
body .page .g5-grid > :last-child:nth-child(5n+4){grid-column:span 2!important}
body .page .hhv-pillars > :last-child:nth-child(4n+1){grid-column:span 4!important}
body .page .hhv-pillars > :last-child:nth-child(4n+2){grid-column:span 3!important}
body .page .hhv-pillars > :last-child:nth-child(4n+3){grid-column:span 2!important}
body .page .jk-branch-grid > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .jk-cands > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .jk-dv-grid > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .jk-dv-grid > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .jk-km-four > :last-child:nth-child(4n+1){grid-column:span 4!important}
body .page .jk-km-four > :last-child:nth-child(4n+2){grid-column:span 3!important}
body .page .jk-km-four > :last-child:nth-child(4n+3){grid-column:span 2!important}
body .page .jk-km-seals > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .jk-tally-grid > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .jk-void-grid > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .jk-yong > :last-child:nth-child(4n+2){grid-column:span 4!important}
body .page .jk-yong > :last-child:nth-child(4n+3){grid-column:span 3!important}
body .page .jk-yong > :last-child:nth-child(4n){grid-column:span 2!important}
body .page .lj-bd-kes > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .lj-four > :last-child:nth-child(4n+2){grid-column:span 4!important}
body .page .lj-four > :last-child:nth-child(4n+3){grid-column:span 3!important}
body .page .lj-four > :last-child:nth-child(4n){grid-column:span 2!important}
body .page .lj-lk-row > :last-child:nth-child(12n+1){grid-column:span 12!important}
body .page .lj-lk-row > :last-child:nth-child(12n+2){grid-column:span 11!important}
body .page .lj-lk-row > :last-child:nth-child(12n+3){grid-column:span 10!important}
body .page .lj-lk-row > :last-child:nth-child(12n+4){grid-column:span 9!important}
body .page .lj-lk-row > :last-child:nth-child(12n+5){grid-column:span 8!important}
body .page .lj-lk-row > :last-child:nth-child(12n+6){grid-column:span 7!important}
body .page .lj-lk-row > :last-child:nth-child(12n+7){grid-column:span 6!important}
body .page .lj-lk-row > :last-child:nth-child(12n+8){grid-column:span 5!important}
body .page .lj-lk-row > :last-child:nth-child(12n+9){grid-column:span 4!important}
body .page .lj-lk-row > :last-child:nth-child(12n+10){grid-column:span 3!important}
body .page .lj-lk-row > :last-child:nth-child(12n+11){grid-column:span 2!important}
body .page .lj-stages > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .lj-stages > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .lj-three > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .lj-three > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .lj-xd-chuan > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .lj-xd-chuan > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .lj-xd-meta > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .ly-bingyao > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .ly-dv-grid > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .ly-dv-grid > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .ly-fives > :last-child:nth-child(5n+2){grid-column:span 5!important}
body .page .ly-fives > :last-child:nth-child(5n+3){grid-column:span 4!important}
body .page .ly-fives > :last-child:nth-child(5n+4){grid-column:span 3!important}
body .page .ly-fives > :last-child:nth-child(5n){grid-column:span 2!important}
body .page .mh-camp-grid > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .mh-stages > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .mh-stages > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .mh-ticks > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .palace-grid > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .palace-grid > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .qm-dirs > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .qm-dirs > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .qm-ju-grid > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .qm-ju-grid > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .qm-l1-map > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .qm-l1-map > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .qm-pal-grid > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .qm-pal-grid > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .qt-chain > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .qt-chain > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .qt-dv-grid > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .qt-lk-flow > :last-child:nth-child(4n+1){grid-column:span 4!important}
body .page .qt-lk-flow > :last-child:nth-child(4n+2){grid-column:span 3!important}
body .page .qt-lk-flow > :last-child:nth-child(4n+3){grid-column:span 2!important}
body .page .qt-nt-grid > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .qt-rates > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .qt-tiles > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .qz-dw-mq-list > :last-child:nth-child(6n+1){grid-column:span 6!important}
body .page .qz-dw-mq-list > :last-child:nth-child(6n+2){grid-column:span 5!important}
body .page .qz-dw-mq-list > :last-child:nth-child(6n+3){grid-column:span 4!important}
body .page .qz-dw-mq-list > :last-child:nth-child(6n+4){grid-column:span 3!important}
body .page .qz-dw-mq-list > :last-child:nth-child(6n+5){grid-column:span 2!important}
body .page .qz-four > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .qz-fourqa > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .qz-geju > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .qz-grade-bar > :last-child:nth-child(7n+1){grid-column:span 7!important}
body .page .qz-grade-bar > :last-child:nth-child(7n+2){grid-column:span 6!important}
body .page .qz-grade-bar > :last-child:nth-child(7n+3){grid-column:span 5!important}
body .page .qz-grade-bar > :last-child:nth-child(7n+4){grid-column:span 4!important}
body .page .qz-grade-bar > :last-child:nth-child(7n+5){grid-column:span 3!important}
body .page .qz-grade-bar > :last-child:nth-child(7n+6){grid-column:span 2!important}
body .page .qz-palaces > :last-child:nth-child(4n+2){grid-column:span 4!important}
body .page .qz-palaces > :last-child:nth-child(4n+3){grid-column:span 3!important}
body .page .qz-palaces > :last-child:nth-child(4n){grid-column:span 2!important}
body .page .qz-six > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .qz-six > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .sf-blind > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .sf-blind > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .sf-cert > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .sf-chuans > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .sf-chuans > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .sf-flow > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .sf-flow > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .sf-profile > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .sf-profile > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .sf-qs > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .sf-six > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .sf-six > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .sfv-chuans > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .sfv-chuans > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .sfv-dims > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .sfv-dims > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .sw-clash > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .sw-jkf > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .sw-rail > :last-child:nth-child(4n+1){grid-column:span 4!important}
body .page .sw-rail > :last-child:nth-child(4n+2){grid-column:span 3!important}
body .page .sw-rail > :last-child:nth-child(4n+3){grid-column:span 2!important}
body .page .sw-splits > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .sw-splits > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .sw-tiles > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .sw-tiles > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .swv-grid > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .swv-grid > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .swv-jk-board > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .tw-rems > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .tw-says > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .tw-says > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .tw-tiers > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .tw-tiers > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .twv-grid > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .ty-gc-grid > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .ty-gc-grid > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .tyv-ckpis > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .tyv-ckpis > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .tz-cant > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .tz-two > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .tzv-guas > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .tzv-guas > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .w6-row > :last-child:nth-child(6n+1){grid-column:span 6!important}
body .page .w6-row > :last-child:nth-child(6n+2){grid-column:span 5!important}
body .page .w6-row > :last-child:nth-child(6n+3){grid-column:span 4!important}
body .page .w6-row > :last-child:nth-child(6n+4){grid-column:span 3!important}
body .page .w6-row > :last-child:nth-child(6n+5){grid-column:span 2!important}
body .page .xl-cards > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .xl-cards > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .xl-compass-grid > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .xl-lg-notes > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .xl-lg-notes > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .xl-orbit > :last-child:nth-child(6n+1){grid-column:span 6!important}
body .page .xl-orbit > :last-child:nth-child(6n+2){grid-column:span 5!important}
body .page .xl-orbit > :last-child:nth-child(6n+3){grid-column:span 4!important}
body .page .xl-orbit > :last-child:nth-child(6n+4){grid-column:span 3!important}
body .page .xl-orbit > :last-child:nth-child(6n+5){grid-column:span 2!important}
body .page .xl-st-grid > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .xl-st-grid > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .xl-step-meta > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .xs-imp-grid > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .xs-organs > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .xs-pairs > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .xs-santing > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .xs-santing > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .xs-six > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .xs-six > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .xs-tiers > :last-child:nth-child(7n+1){grid-column:span 7!important}
body .page .xs-tiers > :last-child:nth-child(7n+2){grid-column:span 6!important}
body .page .xs-tiers > :last-child:nth-child(7n+3){grid-column:span 5!important}
body .page .xs-tiers > :last-child:nth-child(7n+4){grid-column:span 4!important}
body .page .xs-tiers > :last-child:nth-child(7n+5){grid-column:span 3!important}
body .page .xs-tiers > :last-child:nth-child(7n+6){grid-column:span 2!important}
body .page .xs-times > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .zr-cands-grid > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .zr-clash-grid > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .zr-clock > :last-child:nth-child(12n+1){grid-column:span 12!important}
body .page .zr-clock > :last-child:nth-child(12n+2){grid-column:span 11!important}
body .page .zr-clock > :last-child:nth-child(12n+3){grid-column:span 10!important}
body .page .zr-clock > :last-child:nth-child(12n+4){grid-column:span 9!important}
body .page .zr-clock > :last-child:nth-child(12n+5){grid-column:span 8!important}
body .page .zr-clock > :last-child:nth-child(12n+6){grid-column:span 7!important}
body .page .zr-clock > :last-child:nth-child(12n+7){grid-column:span 6!important}
body .page .zr-clock > :last-child:nth-child(12n+8){grid-column:span 5!important}
body .page .zr-clock > :last-child:nth-child(12n+9){grid-column:span 4!important}
body .page .zr-clock > :last-child:nth-child(12n+10){grid-column:span 3!important}
body .page .zr-clock > :last-child:nth-child(12n+11){grid-column:span 2!important}
body .page .zr-compass > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .zr-compass > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .zr-dv-grid > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .zr-dy-five > :last-child:nth-child(5n+1){grid-column:span 5!important}
body .page .zr-dy-five > :last-child:nth-child(5n+2){grid-column:span 4!important}
body .page .zr-dy-five > :last-child:nth-child(5n+3){grid-column:span 3!important}
body .page .zr-dy-five > :last-child:nth-child(5n+4){grid-column:span 2!important}
body .page .zr-dy-top > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .zr-hours > :last-child:nth-child(6n+2){grid-column:span 6!important}
body .page .zr-hours > :last-child:nth-child(6n+3){grid-column:span 5!important}
body .page .zr-hours > :last-child:nth-child(6n+4){grid-column:span 4!important}
body .page .zr-hours > :last-child:nth-child(6n+5){grid-column:span 3!important}
body .page .zr-hours > :last-child:nth-child(6n){grid-column:span 2!important}
body .page .zr-legend > :last-child:nth-child(3n+2){grid-column:span 3!important}
body .page .zr-legend > :last-child:nth-child(3n){grid-column:span 2!important}
body .page .zr-pillars > :last-child:nth-child(4n+1){grid-column:span 4!important}
body .page .zr-pillars > :last-child:nth-child(4n+2){grid-column:span 3!important}
body .page .zr-pillars > :last-child:nth-child(4n+3){grid-column:span 2!important}
body .page .zr-pillars4 > :last-child:nth-child(4n+2){grid-column:span 4!important}
body .page .zr-pillars4 > :last-child:nth-child(4n+3){grid-column:span 3!important}
body .page .zr-pillars4 > :last-child:nth-child(4n){grid-column:span 2!important}
body .page .zr-rub-asides > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .zr-says-grid > :last-child:nth-child(3n+1){grid-column:span 3!important}
body .page .zr-says-grid > :last-child:nth-child(3n+2){grid-column:span 2!important}
body .page .zr-schools-grid > :last-child:nth-child(2n+1){grid-column:span 2!important}
body .page .zr-spirits > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .zr-verdict > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .zr-wide > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .zr-yiji > :last-child:nth-child(2n){grid-column:span 2!important}
body .page .zw-se-row > :last-child:nth-child(5n+1){grid-column:span 5!important}
body .page .zw-se-row > :last-child:nth-child(5n+2){grid-column:span 4!important}
body .page .zw-se-row > :last-child:nth-child(5n+3){grid-column:span 3!important}
body .page .zw-se-row > :last-child:nth-child(5n+4){grid-column:span 2!important}
body .page .zw-zs-grid > :last-child:nth-child(4n+1){grid-column:span 4!important}
body .page .zw-zs-grid > :last-child:nth-child(4n+2){grid-column:span 3!important}
body .page .zw-zs-grid > :last-child:nth-child(4n+3){grid-column:span 2!important}
body .page .zwf-head > :last-child:nth-child(5n+1){grid-column:span 5!important}
body .page .zwf-head > :last-child:nth-child(5n+2){grid-column:span 4!important}
body .page .zwf-head > :last-child:nth-child(5n+3){grid-column:span 3!important}
body .page .zwf-head > :last-child:nth-child(5n+4){grid-column:span 2!important}
</style>"""

_FOOTER_CSS = """<style id="yaohu-footer-v4">
/* 卷末落款 v4 · 爻狐暖橙极简题签：纯纸面、无左框线、无渐变底；单行古雅落款句 */
body .page .end-note{position:relative!important;margin:5mm 0 2mm!important;padding:0!important;border:0!important;background:transparent!important}
body .page .end-note footer{display:block!important;margin:0 0 3.2mm!important;padding:2mm 0!important;border:0!important;
 border-top:.5pt solid var(--line2)!important;border-bottom:.5pt solid var(--line)!important;
 font-family:var(--sans)!important;font-size:7.8pt!important;line-height:1.78!important;letter-spacing:.02em!important;
 color:var(--muted)!important;max-width:none!important;text-wrap:pretty!important}
body .page .end-note footer::before{content:"";display:inline-block;width:1.4mm;height:1.4mm;margin-right:2mm;
 background:var(--fox-deep)!important;vertical-align:.1em}
body .page .end-note .be-grid{position:relative!important;display:grid!important;grid-template-columns:minmax(0,1fr) 25mm!important;
 gap:4mm!important;align-items:center!important;margin:0!important;padding:2.6mm 0!important;border:0!important;
 border-top:.5pt solid var(--line)!important;border-bottom:.5pt solid var(--line)!important;
 background:transparent!important;box-shadow:none!important;page-break-inside:avoid!important;break-inside:avoid!important}
body .page .end-note .be-grid::after{content:none!important;display:none!important}
body .page .end-note .be-copy{position:relative!important;z-index:1!important;min-width:0!important;order:1!important}
body .page .end-note .be-kicker{display:inline-flex!important;align-items:center!important;gap:1.6mm!important;
 font-family:var(--sans)!important;font-size:6pt!important;font-weight:800!important;letter-spacing:.22em!important;
 color:var(--fox-deep)!important;line-height:1.4!important}
body .page .end-note .be-kicker::before{content:""!important;width:1.3mm!important;height:1.3mm!important;background:var(--fox)!important}
body .page .end-note .be-title{margin:1.8mm 0 0!important;padding-left:0!important;position:static!important;
 font-family:var(--serif)!important;font-size:12pt!important;font-weight:800!important;letter-spacing:.12em!important;
 line-height:1.5!important;color:var(--ink)!important;display:flex!important;flex-direction:row!important;
 align-items:baseline!important;flex-wrap:wrap!important;gap:0!important}
body .page .end-note .be-title::before{content:none!important;display:none!important}
body .page .end-note .be-title span{display:inline!important;padding-left:0!important}
body .page .end-note .be-title span:last-child{color:var(--fox-deep)!important}
body .page .end-note .be-sign{display:inline-flex!important;align-items:center!important;gap:1.8mm!important;
 margin-top:2mm!important;font-family:var(--serif)!important;font-size:7.4pt!important;font-weight:700!important;
 letter-spacing:.14em!important;color:var(--ink2)!important;line-height:1.4!important}
body .page .end-note .be-stamp{display:inline-flex!important;align-items:center!important;justify-content:center!important;
 width:4.8mm!important;height:4.8mm!important;border:.5pt solid var(--cinnabar)!important;background:var(--cinnabar)!important;
 color:#fff!important;box-shadow:none!important;font-family:var(--serif)!important;font-size:6.2pt!important;
 font-weight:700!important;line-height:1!important;transform:rotate(-2deg)!important}
body .page .end-note .be-art{position:relative!important;z-index:1!important;order:2!important;display:flex!important;
 align-items:center!important;justify-content:flex-end!important;width:auto!important;height:auto!important;
 padding:0!important;background:transparent!important;border:0!important;border-radius:0!important;
 overflow:visible!important;box-shadow:none!important}
body .page .end-note .be-art img{display:block!important;width:24mm!important;max-width:24mm!important;height:auto!important;
 mix-blend-mode:multiply!important;border:0!important;border-radius:0!important;box-shadow:none!important}
</style>"""

_COVER_CSS = """<style id="yaohu-cover-v1">
/* 卷首题头 v1：本报告为连续长卷、不按页分隔；封面压缩为紧凑题头，清除整页留白与重复元素 */
body .page .brand-cover{display:block!important;min-height:0!important;height:auto!important;
 padding:0 0 3.6mm!important;margin:0 0 4.2mm!important;page-break-after:auto!important;break-after:auto!important;
 overflow:visible!important}
body .page .brand-cover .bc-masthead{display:flex!important;align-items:center!important;justify-content:space-between!important;
 gap:5mm!important;padding:0 0 2.4mm!important;margin:0 0 4.2mm!important;border-bottom:.5pt solid var(--line2)!important}
body .page .brand-cover .bc-logo .logo-mark{width:10.5mm!important;height:10.5mm!important;flex:0 0 10.5mm!important}
body .page .brand-cover .bc-logo .logo-word .bw{font-size:14pt!important;line-height:1.15!important}
body .page .brand-cover .bc-logo .logo-word .bs{font-size:5.6pt!important;letter-spacing:.28em!important}
body .page .brand-cover .bc-logo .logo-seal{width:7mm!important;height:7mm!important}
body .page .brand-cover .bc-imprint{font-size:6.2pt!important;letter-spacing:.12em!important}
body .page .brand-cover .bc-layout{display:grid!important;grid-template-columns:minmax(0,1fr) 52mm!important;
 gap:7mm!important;align-items:center!important;margin:0!important}
body .page .brand-cover .bc-copy{min-width:0!important}
body .page .brand-cover .ck{display:inline-flex!important;align-items:center!important;gap:1.6mm!important;
 margin:0!important;padding:0!important;background:transparent!important;color:var(--fox-deep)!important;
 font-family:var(--sans)!important;font-size:6.2pt!important;font-weight:800!important;letter-spacing:.26em!important}
body .page .brand-cover .ck::before{content:""!important;display:inline-block!important;width:1.4mm!important;
 height:1.4mm!important;background:var(--fox)!important}
body .page .brand-cover h1{margin:2mm 0 0!important;font-family:var(--serif)!important;font-size:26pt!important;
 font-weight:900!important;letter-spacing:.02em!important;line-height:1.24!important;color:var(--ink)!important}
body .page .brand-cover .rule{width:30mm!important;height:1.6mm!important;margin:2.8mm 0 0!important}
body .page .brand-cover .sub{display:none!important}
body .page .brand-cover .stand{display:inline-flex!important;align-items:baseline!important;max-width:100%!important;
 margin:2.6mm 0 0!important;padding:1.2mm 2.2mm!important;border:0!important;
 border-left:1.6pt solid var(--fox-deep)!important;background:rgba(251,235,221,.4)!important;
 font-family:var(--serif)!important;font-size:8.8pt!important;line-height:1.7!important;color:var(--ink2)!important}
body .page .brand-cover .stand i{margin-right:2mm!important;padding:.2mm 1.2mm!important;background:var(--ink)!important;
 color:#fff!important;font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:700!important;
 letter-spacing:.1em!important}
body .page .brand-cover .cover-verdict{margin:3mm 0 0!important;padding:2mm 3mm!important;border:0!important;
 border-left:2pt solid var(--fox)!important;background:#FCFBF8!important}
body .page .brand-cover .cover-verdict .cv-l{font-size:6pt!important;letter-spacing:.16em!important;
 color:var(--fox-deep)!important}
body .page .brand-cover .cover-verdict .cv-v{margin:1mm 0 0!important;font-family:var(--serif)!important;
 font-size:11pt!important;font-weight:700!important;line-height:1.72!important;color:var(--ink)!important}
body .page .brand-cover .bc-art{display:flex!important;flex-direction:column!important;align-items:center!important;
 justify-content:center!important;margin:0!important;padding:0!important}
body .page .brand-cover .bc-art img{display:block!important;width:auto!important;max-width:50mm!important;
 max-height:48mm!important;height:auto!important;mix-blend-mode:multiply!important;border:0!important}
body .page .brand-cover .bc-art figcaption{margin-top:1.2mm!important;font-size:6pt!important;
 letter-spacing:.08em!important;color:var(--muted)!important}
body .page .brand-cover .bc-art .bc-seal{display:none!important}
body .page .brand-cover .kpis{margin:3.4mm 0 0!important;padding:0!important}
body .page .brand-cover .kpi-row{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:0!important;border:0!important;border-top:.5pt solid var(--line2)!important;border-bottom:.5pt solid var(--line)!important;
 padding:2.2mm 0!important;margin:0!important}
body .page .brand-cover .kpi{padding:0 4mm!important;border:0!important;border-left:.5pt solid var(--line)!important;
 background:transparent!important}
body .page .brand-cover .kpi:first-child{padding-left:0!important;border-left:0!important}
body .page .brand-cover .kpi .l{font-family:var(--sans)!important;font-size:5.8pt!important;font-weight:800!important;
 letter-spacing:.18em!important;color:var(--fox-deep)!important;line-height:1.4!important}
body .page .brand-cover .kpi .l::before{width:1.4mm!important;height:1.4mm!important;margin-right:1.4mm!important}
body .page .brand-cover .kpi .v{margin-top:.5mm!important;font-family:var(--serif)!important;font-size:9.4pt!important;
 font-weight:700!important;line-height:1.45!important;color:var(--ink)!important}
body .page .brand-cover .kpi .s{margin-top:.2mm!important;font-size:5.8pt!important;color:var(--muted)!important}
body .page .brand-cover .bc-colophon{display:none!important}
</style>"""

_DESKTOP_FIT_CSS = """<style id="yaohu-desktop-fit">
/* 手机端与电脑端保持同一 A4 版面：桌面样式不重排，整页按屏宽等比缩放；不横向滚动，可双指放大（纯 CSS，无需脚本） */
html,body{max-width:100%;overflow-x:hidden}
body .page{zoom:min(1, calc(100vw / 793.7px))}
@supports not (zoom: min(1, calc(100vw / 793.7px))){
  body .page{zoom:0.49}
  @media (max-width:392px){body .page{zoom:0.45}}
  @media (max-width:360px){body .page{zoom:0.40}}
  @media (max-width:340px){body .page{zoom:0.37}}
  @media (max-width:320px){body .page{zoom:0.34}}
  @media (max-width:280px){body .page{zoom:0.30}}
}
</style>"""


def _desktop_fit_lock(html):
    """手机端与电脑端同一版面：停用 max-width 响应式重排 + 整页 A4 等比缩放（不横向滚动、可双指放大）。"""
    if not isinstance(html, str):
        return html
    if 'name="viewport"' in html:
        html = re.sub(
            r'<meta\s+name="viewport"[^>]*>',
            '<meta name="viewport" content="width=device-width,initial-scale=1,'
            'minimum-scale=0.25,maximum-scale=5,user-scalable=yes">',
            html, count=1)

    def _lock_style(m):
        css = m.group(0)
        if 'id="yaohu-desktop-fit"' in css:
            return css

        def _disable_max(mm):
            head = mm.group(1)
            if 'min-width:99999px' in head:
                return mm.group(0)
            return head + ' and (min-width:99999px){'

        return re.sub(r'(@media[^{]*max-width[^{]*)\{', _disable_max, css)

    html = re.sub(r'<style[^>]*>[\s\S]*?</style>', _lock_style, html)
    if 'id="yaohu-desktop-fit"' not in html:
        html = html.replace('</head>', _DESKTOP_FIT_CSS + '\n</head>', 1)
    if 'id="yaohu-grid-fill"' not in html:
        html = html.replace('</head>', _GRID_FILL_CSS + '\n</head>', 1)
    html = re.sub(r'\n?<style id="yaohu-footer-v\d+">[\s\S]*?</style>', '', html)
    html = html.replace('</head>', _FOOTER_CSS + '\n</head>', 1)
    html = re.sub(r'\n?<style id="yaohu-cover-v\d+">[\s\S]*?</style>', '', html)
    html = html.replace('</head>', _COVER_CSS + '\n</head>', 1)
    return html


def to_html(doc):
    meta = doc["meta"]
    digest = _reading_digest(doc)
    parts = []
    _CUR["name"] = str(meta.get("方法") or "")
    _CUR["slug"] = _shufa_slug(_CUR["name"])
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
    hero_kind = "jade"
    hero_b64 = _load_brand_b64(hero_kind)
    _, hero_alt, hero_caption = _BRAND_IMAGES["jade"]
    seal_svg = ('<svg viewBox="0 0 64 64" aria-hidden="true"><rect x="1" y="1" width="62" height="62" rx="9" fill="#B23A2A"/>'
                '<g fill="none" stroke="#FDFBF6" stroke-width="4.4" stroke-linecap="round">'
                '<line x1="21" y1="12" x2="43" y2="29"/><line x1="43" y1="12" x2="21" y2="29"/>'
                '<line x1="21" y1="35" x2="43" y2="52"/><line x1="43" y1="35" x2="21" y2="52"/></g></svg>')
    parts.append(f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{_e(doc['title'])}</title><style>{_CSS}</style></head><body data-shufa="{_e(_CUR['slug'])}">
<div class="page">
<section class="cover brand-cover">
  <div class="bc-masthead">
    <div class="logo bc-logo">
      <div class="logo-mark"><img src="data:image/jpeg;base64,{MASCOT_B64}" alt="涂青玉·完整灵狐主标"></div>
      <div class="logo-word"><div class="bw">{_e(brand)}</div><div class="bs">{_e(brand_sub)}</div></div>
      <div class="logo-seal">{seal_svg}</div>
    </div>
    <div class="bc-imprint"><span>占断报告</span><i>典藏本</i></div>
  </div>
  <div class="bc-layout">
    <div class="bc-copy">
      <div class="ck">一 爻 知 几</div>
      <h1>{_e(doc['title'])}</h1>
      <div class="rule"></div>
      <div class="sub">{_e(meta.get('方法') or '')}{('　·　' + _e(meta['占期'])) if meta.get('占期') else ''}</div>
      {f'<p class="stand"><i>问事</i>{_e(ask)}</p>' if ask else ''}
      {verdict_html}
    </div>
    <figure class="bc-art">
      <img src="data:image/jpeg;base64,{hero_b64}" alt="{hero_alt}">
      <figcaption><i>涂青玉</i><span>{hero_caption}</span></figcaption>
      <div class="bc-seal"><span>一爻</span><span>知几</span></div>
    </figure>
  </div>
  <div class="kpis">{kpi_html}</div>
  <div class="bc-colophon"><span>爻狐涂知 · 个人命理典藏册</span><span>观象 · 知几 · 决疑</span></div>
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
        items = "".join(
            f'<div class="tb-kv-item"><i>{_e(t["词"])}</i><b>{_e(t["义"])}</b>'
            f'<span class="tb-kv-note">本盘：{_e(t["盘"] or "—")}</span></div>'
            for t in doc["terms"])
        parts.append(f'<h2>术语小抄</h2><div class="tb"><div class="tb-kv">{items}</div></div>')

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

    end_head = ("" if any(re.match(r"^\s*免责", s.get("title") or "") for s in source)
                else "<h2>免责声明</h2>")
    parts.append(
        '<section class="end-note">'
        + end_head
        + "<footer>本册由爻狐涂知依据传统术数典籍与盘面事实推演生成。"
        + f"{_e(doc['disclaimer'])}</footer>"
        + '<div class="be-grid">'
        f'<div class="be-art"><img src="data:image/jpeg;base64,{hero_b64}" alt="{hero_alt}"></div>'
        '<div class="be-copy"><div class="be-kicker">爻狐涂知 · 一爻知几</div>'
        '<p class="be-title"><span>观其象，玩其辞，</span><span>知其几。</span></p>'
        '<div class="be-sign"><span class="be-stamp">爻</span><span>涂青玉 · 敬呈</span></div></div>'
        '</div></section>')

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
    out = "".join(parts)
    out = re.sub(r'<h2>([^<]+)</h2>', r'<h2><span class="h2-t">\1</span></h2>', out)
    if any(k in out for k in ('pn-touzi', 'pn-ziwei', 'pn-jinkou', 'pn-yao6')) \
            and _TOUZI_PAN_CSS not in out:
        out = out.replace('</style>', _TOUZI_PAN_CSS + '\n</style>', 1)
    if _POLISH_CSS.strip() not in out:
        out = out.replace('</style>', _POLISH_CSS + '\n</style>', 1)
    if _EDITORIAL_CSS.strip() not in out:
        out = out.replace('</style>', _EDITORIAL_CSS + '\n</style>', 1)
    _atlas_mod = _atlas()
    if _atlas_mod is not None:
        out = _atlas_mod.apply(out, shufa=_CUR["slug"])
        if hasattr(_atlas_mod, "soften_ink"):
            out = _atlas_mod.soften_ink(out)
    _ds_mod = _ds()
    if _ds_mod is not None:
        out = _ds_mod.inject_contract(out, _CUR["name"] or _CUR["slug"])
        cir = (doc.get("content_ir") or {}).get("summary") or {}
        if cir and 'name="ir-schema"' not in out:
            metas = ('<meta name="ir-schema" content="%s">\n'
                     '<meta name="ir-sections" content="%s">\n'
                     '<meta name="ir-semantic-coverage" content="%s">\n'
                     % (_e(cir.get("schema", "content-ir-v1")),
                        _e(cir.get("section_count", 0)),
                        _e(cir.get("semantic_coverage", 1.0))))
            out = out.replace("</head>", metas + "</head>", 1)
    cf = doc.get("cross_facts") or {}
    if cf and 'name="yaohu-cross-facts"' not in out:
        try:
            import json as _json
            _cfj = _json.dumps(cf, ensure_ascii=False, separators=(",", ":"))
            out = out.replace("</head>",
                              '<meta name="yaohu-cross-facts" content="%s">\n</head>' % _e(_cfj), 1)
        except Exception:
            pass
    _cc_mod = _cssclean()
    if _cc_mod is not None:
        try:
            out, _cc_stats = _cc_mod.clean_html(out)
        except Exception:
            pass
    out = _strip_emoji_output(out)
    out = _desktop_fit_lock(out)
    return out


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


def write(doc, out_prefix, gate=None):
    """写出 md + html，返回 (md_path, html_path)。缺段直接拒绝（不产出残缺报告）。

    `gate(md_text, html_text)`：交付门。给定时先对渲染结果跑校验，不过就抛异常、**不落盘**，
    避免「先写坏文件再发现不合格」。
    """
    from util import workplace

    out_prefix = workplace.output_path(out_prefix, "report")
    md_text, html_text = to_md(doc), to_html(doc)
    if gate is not None:
        gate(md_text, html_text)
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
    if "--payload" in argv or any(str(x).startswith("--payload=") for x in (argv or [])):
        print("报告只从厚解读底稿生成，不再接受 --payload 直出。")
        print("请改用：cast.py <术法> --report-from <底稿.md> --out <报告前缀>")
        return 2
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
