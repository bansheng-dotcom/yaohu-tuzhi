# -*- coding: utf-8 -*-
"""报告产线·通用适配器：厚解读底稿 → duan-v1 payload → md/html。

为什么只有这一条产线
--------------------
报告不是某个术法的私产。`util.report` 是唯一渲染器（duan-v1 → Markdown + 自包含 HTML），
术法侧只负责「把盘面事实与断语喂进 payload」，不各写一套排版。这样各术的对外交付物
结构一致：盘面事实 / 原文依据 / 断语与依据 / 应期 / 趋吉避凶 / 白话解读 / 边界 / 免责。

唯一入口
--------
`emit_from_source()`：只读一份按 `docs/<术>.md`「输出格式」写好的厚解读底稿（Markdown）
出报告（`cast.py <术法> --report-from 底稿.md --out <前缀>`），不重跑术法，也不解析
脚本终端输出——终端输出只服务于人工阅读，不进报告。

专用装配
--------
`util.touzi_report`（投资占验）另有专用装配器：从行情与多窗结果直接构造 payload，
不走本模块，但共用 `util.report` 渲染。

口径（与 SKILL.md「输出规范」一致，不得放宽）
---------------------------------------------
只写本术能断的范围；不出现内部编号、脚本信息、价格/数额/买卖指令；应期只作观察刻度；
免责与边界每次必附。
"""
import datetime as _dt
import contextlib
import html
import io
import os
import re
import sys

# cast.py 子命令 → 术法名
CLI_SHUAFA = {
    "meihua-time": "梅花", "meihua": "梅花", "meihua-num": "梅花",
    "meihua-guanwu": "梅花", "meihua-shengyin": "梅花", "meihua-zishu": "梅花",
    "meihua-duanfa": "梅花", "xiaoliuren": "小六壬", "liuyao": "六爻",
    "liuren": "大六壬", "jinkoujue": "金口诀", "qimen": "奇门", "taiyi": "太乙神数",
    "bazi": "八字", "bazi-liunian": "八字", "liuyue": "八字", "zhiwei": "紫微斗数",
    "ziwei": "紫微斗数",
    "qizheng": "七政四余", "fengshui": "风水", "zeri": "择日", "hehun": "八字合婚",
    "touzi": "投资占验", "shefu": "射覆", "shiwu": "失物寻人",
    "cezi": "测字", "xiangshu": "相术", "tianwen": "天文占", "tianwenzhan": "天文占",
    "qita": "其他", "other": "其他", "cross": "多术互参",
}

LIMITATION = ("本报告只呈现该术在本次盘面能断的范围（倾向、关系、应期提示）；"
              "不得由卦象推断具体价格、金额、点位、买卖指令或替代医疗/法律/投资等专业判断。")

DISCLAIMER = ("以上内容属传统术数文化研习，仅供娱乐与文化参考，不构成医疗、法律、投资、"
              "婚姻等任何专业决策依据。重大事项请咨询相应专业人士、理性判断。")

# Markdown 厚解读底稿识别：# 文档标题 / ## 大段 / ### 子节 / #### 细项
_MD_HEAD_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
_MD_FENCE_RE = re.compile(r"^(`{3,}|~{3,})")
_MD_TABLE_SEP_RE = re.compile(r"^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?\s*$")


def shufa_of(cmd):
    return CLI_SHUAFA.get(cmd, cmd or "占卜")


# 术语小抄：只解释本盘真出现的词，避免堆词典
TERMS = {
    "用神": "六爻里代表所问之事的那个六亲（问财看妻财、问事业看官鬼、问文书看父母）",
    "妻财": "代表钱、财物、收益的那一爻",
    "官鬼": "代表压力、约束、疾病、政策的那一爻",
    "兄弟": "代表劫财、竞争、同辈",
    "子孙": "代表生财之源、福气、解忧之物",
    "父母": "代表文书、房子、消息、长辈",
    "世爻": "代表你自己（或你这一方）",
    "应爻": "代表对方、市场、外部环境",
    "旬空": "这一爻暂时落空：事情虚而未实，出了这旬才填实",
    "月破": "被月令冲掉，力量受损，像被戳破的气球",
    "动爻": "会变的爻，一动就生变，事情往往由它起",
    "旺衰": "用神在这段时间的力量（旺/相/休/囚/死）",
    "六冲": "六爻的冲卦，波动大、来得快去得也快",
    "体用": "梅花里「体」是你与持仓，「用」是对方与外部反馈，看两者谁生谁克",
    "体卦": "梅花里代表自己一方的卦",
    "用卦": "梅花里代表对方一方的卦",
    "互卦": "过程：事情中间会怎么走",
    "变卦": "结果：事情最后变成什么",
    "落宫": "小六壬掐到的宫位，定快慢吉凶（大安/留连/速喜/赤口/小吉/空亡）",
    "三传": "大六壬的初传/中传/末传，对应开头/中段/结尾",
    "格局": "某术法里成型的组合名（如「八专」「稼穑」），代表一类特征",
    "值使": "奇门当值的门，代表事情推进的通道；门吉则路通",
    "生门": "奇门八门之一，主生机与财路",
    "甲子戊": "奇门里的财神（戊为钱财之象）",
    "四位": "金口诀的人元/贵神/将神/地分，对应天时/外力/财/地",
    "五动": "金口诀的财动/贼动/妻动/鬼动/官动，是四位生克的成型判断",
    "建除": "择日十二神（建除满平定执破危成收开闭），配黄道黑道判当日宜忌",
    "黄道": "吉日；对立面是黑道（凶日）",
    "日主": "八字里代表你自己的那个天干",
    "命宫": "紫微/七政里代表这盘核心的宫位",
    "大限": "十年一步的运势段落",
    "流年": "当年的运势",
    "岁运": "八字里的流年与大运",
}

_JKJ_TERMS = {
    "人元": ("四位最上一格，主外、来客、事之始", lambda text, facts: _fact_val(facts, "人元")),
    "贵神": ("十二贵神之一，为「主」，主中间人、尊长与贵气", lambda text, facts: _fact_val(facts, "贵神")),
    "将神": ("月将，为「相」，主事体与财位", lambda text, facts: _fact_val(facts, "将神")),
    "地分": ("四位最下一格，主事之成、方位与落点", lambda text, facts: _fact_val(facts, "地分")),
    "用爻": ("四位中定事体的那一格，决定全盘落点", lambda text, facts: _jkj_yongyao(text)),
    "五动": ("妻动/官动/贼动/财动/鬼动，四位相克成型的五种动象", lambda text, facts: _jkj_moves(text, "五动")),
    "三动": ("父母动/子孙动/兄弟动，四位相生同行的三种旁动", lambda text, facts: _jkj_moves(text, "三动")),
    "旺相休囚": ("五行在当季的旺、相、死、囚、休五态，定力度", lambda text, facts: _jkj_wangxiu(text)),
    "旬空": ("日旬轮空的两支；落空者事多虚、失物难寻", lambda text, facts: _jkj_table_val(text, "旬空")),
    "驿马": ("日支三合马星；入课主迁动、迅速，走失则去远难获", lambda text, facts: _jkj_table_val(text, "驿马")),
    "四位": ("金口诀的人元/贵神/将神/地分四格，定一时一事", lambda text, facts: "／".join(
        x for x in (_fact_val(facts, "人元"), _fact_val(facts, "贵神"),
                    _fact_val(facts, "将神"), _fact_val(facts, "地分")) if x) or "四格立盘"),
    "聚管": ("四位五行组合成型的课名断，12 条；无专条不套近似", lambda text, facts: "本盘无专条"),
}
_JKJ_TERM_ORDER = ["人元", "贵神", "将神", "地分", "用爻", "五动", "三动", "旺相休囚", "旬空", "驿马"]


def _fact_val(facts, name):
    for f in facts or []:
        if (f.get("name") or "").strip() == name:
            return str(f.get("value") or "").strip()
    return ""


def _jkj_yongyao(text):
    m = re.search(r"用爻\s*[＝=]\s*\*{0,2}([^*\n，。；]+)", text or "")
    return m.group(1).strip() if m else ""


def _jkj_moves(text, kind):
    names = ("妻动", "官动", "贼动", "财动", "鬼动") if kind == "五动" else ("父母动", "子孙动", "兄弟动")
    hit = [n for n in names if re.search(r"\|\s*" + n + r"\s*\|[^\n]*命中", text or "")]
    if hit:
        return "命中「" + "、".join(hit) + "」"
    if re.search(r"\|\s*" + kind + r"\s*\|[^\n]*命中", text or ""):
        m = re.search(r"\|\s*" + kind + r"\s*\|[^|]*\|\s*\*{0,2}([^|*（(]+)", text or "")
        return "命中「" + (m.group(1).strip() if m else kind) + "」"
    return "本课未中"


def _jkj_wangxiu(text):
    out = []
    for wx in ("水", "木", "火", "土", "金"):
        m = re.search(r"\|\s*" + wx + r"\s*\|\s*\*{0,2}(旺|相|死|囚|休)\*{0,2}\s*\|", text or "")
        if m:
            out.append(wx + m.group(1))
    return " ".join(out)


def _jkj_table_val(text, key):
    m = re.search(r"\|\s*" + re.escape(key) + r"\s*\|\s*([^|\n]+?)\s*\|", text or "")
    return m.group(1).strip() if m else ""


def _find_terms_jkj(text, facts=None):
    out = []
    for term in _JKJ_TERM_ORDER:
        if term not in (text or ""):
            continue
        meaning, getter = _JKJ_TERMS[term]
        try:
            val = (getter(text, facts) or "").strip()[:40]
        except Exception:
            val = ""
        out.append({"词": term, "义": meaning, "盘": val})
    out.sort(key=lambda x: (not x["盘"],))
    withv = [x for x in out if x["盘"]]
    nov = [x for x in out if not x["盘"]][:2] if withv else [x for x in out if not x["盘"]][:4]
    return (withv + nov)[:6]


def find_terms(text, facts=None, shufa=""):
    """从底稿里挑出真出现的术语，并尽量带出它在盘面上的取值。"""
    if shufa == "金口诀":
        return _find_terms_jkj(text, facts)
    out = []
    for term, mean in TERMS.items():
        if term not in (text or ""):
            continue
        hit = ""
        for f in facts or []:
            if term in f.get("name", ""):
                hit = (f.get("value") or "")[:40]
                break
        out.append({"词": term, "义": mean, "盘": hit})
    # 有盘上取值的排前面（读起来才有对照）；无取值的只留 2 条补充
    out.sort(key=lambda x: (not x["盘"],))
    withv = [x for x in out if x["盘"]]
    nov = [x for x in out if not x["盘"]][:2] if withv else [x for x in out if not x["盘"]][:4]
    return (withv + nov)[:6]


class ReportGateError(RuntimeError):
    """底稿没过交付门：内容（fcfv 五率）或形制（盘图／评分条／附录）不达标，拒绝出报告。"""


def _guard_no_overwrite(src_path, out_prefix):
    """底稿与产物同名会互相覆盖（回写稿顶掉底稿），这里先拦下来。"""
    from util import workplace

    md_out = os.path.abspath(workplace.output_path(out_prefix, "report") + ".md")
    if md_out == os.path.abspath(src_path):
        raise ReportGateError(
            "输出会覆盖底稿本身：%s\n"
            "  底稿请放 workplace/厚解读/，报告落 workplace/report/，用不同的 --out 前缀。"
            % md_out)


_SKELETON_SUFFIXES = ("_厚解读", "厚解读", "_底稿", "_draft", "_v2", "_v3")


def _resolve_skeleton(shufa, src_path, explicit=None):
    """定位底稿对应的盘面骨架（用于正式 gate 的骨架对拍）。

    优先级：显式 --skeleton > Workplace/manifest 下与底稿同前缀的骨架。
    找不到就返回 (None, 错误说明)——正式 gate 必须强制骨架对拍，不静默跳过。
    """
    if explicit:
        p = os.path.abspath(os.path.expanduser(explicit))
        if not os.path.isfile(p):
            return None, "指定的盘面骨架不存在：%s" % p
        return p, ""
    try:
        from util import workplace
        mdir = os.path.join(workplace.workplace_dir(), "manifest")
    except Exception as exc:  # pragma: no cover
        return None, "无法定位 Workplace 目录：%s" % exc
    if not os.path.isdir(mdir):
        return None, "未找到盘面骨架目录：%s" % mdir
    stem = os.path.splitext(os.path.basename(src_path))[0]
    bases = [stem]
    for suf in _SKELETON_SUFFIXES:
        if stem.endswith(suf) and stem[:-len(suf)] not in bases:
            bases.append(stem[:-len(suf)])
    cands = []
    for fn in sorted(os.listdir(mdir)):
        if not fn.endswith(".md"):
            continue
        ms = fn[:-3]
        if any(b == ms or b.startswith(ms + "_") or b.startswith(ms + "-")
               for b in bases):
            cands.append(os.path.join(mdir, fn))
    if not cands:
        return None, ("未找到与底稿「%s」对应的盘面骨架（%s/*.md 中无同名/同前缀骨架）。"
                      "请先执行 ① cast.py %s ... --manifest <骨架名>.md 生成骨架，"
                      "或加 --skeleton <骨架.md> 显式指定。" % (stem, mdir, shufa))
    if len(cands) > 1:
        # 同前缀多份时取最新修改的一份（重跑骨架后旧文件仍在属常态）
        cands.sort(key=lambda p: os.path.getmtime(p), reverse=True)
    return cands[0], ""


def _gate_content(shufa, src_path, skeleton=None):
    """内容门：gate.fcfv --strict（五率 + 盘图 + 被否分支 + 可证伪）+ 骨架对拍。

    骨架对拍：把拿到的盘面骨架当「应到清单」，漏行即不合格——正式 gate 强制执行。
    实现位于生产包 scripts/libs/gate/fcfv.py，不再启动子进程调用 tests/ 下脚本。
    """
    try:
        from gate import fcfv
    except Exception as exc:  # noqa: BLE001
        raise ReportGateError("找不到内容门模块 gate.fcfv：%s（不降级放行）" % exc)
    man, why = _resolve_skeleton(shufa, src_path, explicit=skeleton)
    if not man:
        raise ReportGateError("内容门未过：骨架对拍无法执行——%s" % why)
    with open(man, encoding="utf-8") as f:
        head = f.read(100)
    if shufa and shufa not in head:
        raise ReportGateError(
            "内容门未过：骨架与底稿术法不一致——底稿为「%s」，骨架 %s 开头不是「# %s · 盘面骨架」"
            % (shufa, man, shufa))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = fcfv.main([src_path, "--strict", "--manifest", man])
    if rc != 0:
        tail = "\n".join(buf.getvalue().strip().splitlines()[-14:])
        raise ReportGateError(
            "内容门未过（fcfv --strict --manifest 退出 %d）：\n骨架：%s\n%s"
            % (rc, man, tail))


_H2_RE = re.compile(r"<h2[^>]*>(.*?)</h2>", re.S)


def _h2_region(body, keyword):
    """返回正文中标题含 keyword 的 h2 之后、下一个 h2 之前的片段；找不到返回 None。"""
    heads = list(_H2_RE.finditer(body))
    for i, m in enumerate(heads):
        title = re.sub(r"<[^>]+>", "", m.group(1)).strip()
        if keyword in title:
            start = m.end()
            end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
            return title, body[start:end]
    return None


def _gate_gold_layout(body, shufa=""):
    """趋吉避凶 / 风险边界 的最低结构门（对齐 06_八字 / 07_紫微 四份金标）。

    - H2「趋吉避凶」内必须有：趋吉行动盘 + 避凶行动盘 + 白话总结（bh-summary）+ 一小步（step-line）；
    - H2「风险边界」必须是独立章，章内必须落到「判断卡（verdict-card 或旧金标 def-list bound）+ 免责经引 art-note-line」。
    金标自身的旧写法（zw-board / bz-lucky / bz-avoid / def-list bound）放行，保证旧金标可复现。
    多术互参的合参骨架把这章叫「时机与宜忌」，同一章承担趋避盘，故按等价章名识别。
    """
    fails = []
    qj = _h2_region(body, "趋吉避凶")
    if qj is None and ("多术互参" in str(shufa) or "参" in str(shufa)):
        qj = _h2_region(body, "时机与宜忌")
    if qj is None:
        fails.append("缺少「趋吉避凶」章（金标最低标准：趋吉盘 + 避凶盘 + 白话总结 + 一小步）")
    else:
        title, seg = qj
        ji_ok = bool(re.search(r'class="[^"]*\b(art-board--ji|zw-board--ji|bz-lucky|zw-path)\b', seg))
        bi_ok = bool(re.search(r'class="[^"]*\b(art-board--bi|zw-board--bi|bz-avoid)\b', seg))
        if not ji_ok:
            fails.append("「趋吉避凶」章缺少趋吉行动盘（应含 art-board--ji，金标同款双翼/七件套盘）")
        if not bi_ok:
            fails.append("「趋吉避凶」章缺少避凶行动盘（应含 art-board--bi，朱砂顶线 + 忌水印）")
        if "bh-summary" not in seg:
            fails.append("「趋吉避凶」章缺少白话总结（section.bh-summary，金标同款判词图版）")
        if "step-line" not in seg:
            fails.append("「趋吉避凶」章缺少「今日可行的一小步」（div.step-line）")
    fj = _h2_region(body, "风险边界")
    if fj is None:
        fails.append("缺少独立 H2「风险边界」章（金标最低标准）")
    else:
        title, seg = fj
        if "verdict-card" not in seg and not re.search(r'class="[^"]*\bdef-list\s+bound\b', seg):
            fails.append("「风险边界」章未落到判断卡（应含 article.verdict-card.art-vc-plain）")
        if "art-note-line" not in seg:
            fails.append("「风险边界」章缺少免责经引（blockquote.art-note-line）")
    return fails


def _gate_structure(shufa, md_text, html_text):
    """形制门：版面必须是结构化组件，不许静默降级成兜底外观。"""
    fails = []
    if "sb-row total" in html_text:
        fails.append("层次精讲评分条落入兜底分支（判分写 `25/40`；写 `25 分·XX` 不会有进度条）")
    if re.search(r'<span class="h2-t">[^<]*附录', html_text) or \
            re.search(r"(?m)^##\s*[^#\n]*附录", md_text):
        fails.append("正文出现附录章（骨架的「附录（五件）」应被剥离，内部字段不进读者版）")
    if shufa == "八字" and 'class="sz-grid"' not in html_text:
        fails.append("八字盘图未渲染为四柱卡（盘图须照抄骨架的四列字符画；"
                     "带左侧标签列的五列写法会退化成残表）")
    if shufa == "小六壬" and "掌位" in md_text and 'class="xl-zhangjue"' not in html_text:
        fails.append("小六壬落宫掌诀组件未渲染（底稿含掌位/口诀，须产出 .xl-zhangjue）")
    if shufa == "大六壬" and "三传遁干" in md_text and 'class="lj-xundun"' not in html_text:
        fails.append("大六壬旬遁组件未渲染（底稿含三传遁干，须产出 .lj-xundun）")
    if shufa == "八字" and "神煞" in md_text and 'class="at-ss bz-shensha"' not in html_text:
        fails.append("八字神煞群谱组件未渲染（底稿含神煞，须产出 .bz-shensha）")
    if shufa == "紫微" and "杂曜" in md_text and "将前" in md_text:
        _zw_miss = [c for c in ("zw-zashi", "zw-shier")
                    if ('class="%s"' % c) not in html_text]
        if _zw_miss:
            fails.append("紫微杂曜谱/四组十二神谱未渲染：缺 %s（底稿含杂曜与四组十二神字段）"
                         % "、".join(_zw_miss))
    if shufa == "紫微" and re.search(r"\d{4}\s*年具体怎么读", md_text) and 'class="zw-yread"' not in html_text:
        fails.append("紫微流年读法谱未渲染：底稿含「XXXX 年具体怎么读」段落，须产出 .zw-yread 图版")
    if shufa == "七政四余" and re.search(r"\d{4}\s*年具体怎么读", md_text) and 'class="qz-yread"' not in html_text:
        fails.append("七政流年读法谱未渲染：底稿含「XXXX 年具体怎么读」段落，须产出 .qz-yread 图版")
    if shufa == "风水":
        _fs_need = ("fs-pan", "fs-lp-grid", "fs-lp-cell", "fs-bd-cap", "fs-you",
                    "fs-fly", "fs-overlay", "fs-ov-cell", "fs-sha", "fs-imp-card")
        _fs_miss = [c for c in _fs_need
                    if not re.search(r'class="[^"]*\b' + re.escape(c) + r'\b', html_text)]
        if _fs_miss:
            fails.append("风水必需专属图鉴缺失：%s（v3 九宫纸本罗盘最低标准）" % "、".join(_fs_miss))
        _fs_bad = [c for c in ("at-mosaic", "at-dossiers", "art-ledger", "chart-cols",
                               "ch-grid", "art-fallback")
                   if re.search(r'class="[^"]*\b' + re.escape(c) + r'\b', html_text)]
        if _fs_bad:
            fails.append("风水报告出现通用兜底外观：%s" % "、".join(_fs_bad))
    # 12–20 九术 v3 典藏重设计硬门（2026-12-20）：盘图 v3 专属类 + 必看图鉴在位，禁通用兜底外观
    _v3_need = {
        "投资占验": ("tzv-pan", "tzv-kpis", "tzv-hex-rows", "tzv-guas", "tzv-hrow", "tzv-kpi"),
        "太乙神数": ("tyv-pan", "tyv-grid", "tyv-core", "tyv-side", "tyv-lg"),
        "合婚": ("hhv-pan", "hhv-stage", "hhv-pillars", "hhv-irow", "hhv-metrics"),
        "射覆": ("sfv-pan", "sfv-ch", "sfv-dims", "sfv-dim", "sfv-blind"),
        "失物寻人": ("swv-fw", "swv-grid", "swv-chain", "swv-yao", "swv-y-hex", "swv-jk", "swv-jk-board"),
        "测字": ("czv-pan", "czv-mige", "czv-ledger", "czv-row"),
        "相术": ("xsv-pan", "xsv-bands", "xsv-band", "xsv-obs", "xsv-side", "xsv-sb"),
        "天文占": ("twv-pan", "twv-grid", "twv-item", "twv-sum"),
        "其他": ("qtv-pan", "qtv-board", "qtv-hex", "qtv-ledger", "qtv-row"),
    }
    if shufa in _v3_need:
        _need = _v3_need[shufa]
        _miss = [c for c in _need
                 if not re.search(r'class="[^"]*\b' + re.escape(c) + r'\b', html_text)]
        if _miss:
            fails.append("%s报告必需 v3 典藏图鉴缺失：%s（12–20 九术 v3 盘图最低标准）"
                         % (shufa, "、".join(_miss)))
        _bad = [c for c in ("at-mosaic", "at-dossiers", "art-ledger", "chart-cols",
                            "ch-grid", "art-fallback")
                if re.search(r'class="[^"]*\b' + re.escape(c) + r'\b', html_text)]
        if _bad:
            fails.append("%s报告出现通用兜底外观：%s" % (shufa, "、".join(_bad)))
    # 全术统一金标最低标准（20 术 + 多术互参）：蓝图冻结的专属图鉴签名必须全部在位
    try:
        from util import design_system as _gds
        _bp = _gds.blueprint_for(shufa)
    except Exception:
        _bp = {}
    _sigs = list((_bp or {}).get("dedicatedSignatures") or [])
    if (_bp or {}).get("status") == "frozen" and _sigs:
        _miss_sig = [c for c in _sigs
                     if not re.search(r'class="[^"]*\b' + re.escape(c) + r'\b', html_text)]
        if _miss_sig:
            _gold = ((_bp or {}).get("golds") or ["该术金标样例"])[0]
            fails.append("%s报告未达金标最低标准：缺专属图鉴签名 %s（对照 %s）"
                         % (shufa, "、".join(_miss_sig), _gold))
    if shufa == "合婚":
        # 合婚 v5.3 硬门（2026-12-21）：典藏图鉴在位 + ②盘面解读六节须走三段式（术语解读/白话/提醒点）
        _hh_miss = []
        if 'data-hh-v5="1"' not in html_text:
            _hh_miss.append("v5 总标记 data-hh-v5=1（纸本典藏重排未注入）")
        for _c in ("hh5-compare", "hh5-cm-rail", "hh5-cm-gz--m", "hh5-cm-gz--f",
                   "hh5-cm-tx", "hh5-total", "hh5-pt"):
            if not re.search(r'class="[^"]*\b' + re.escape(_c) + r'\b', html_text):
                _hh_miss.append(_c)
        if _hh_miss:
            fails.append("合婚 v5.3 典藏图鉴缺失：%s" % "、".join(_hh_miss))
        _pos = re.findall(r'<section[^>]*class="[^"]*\bhh-pos\b[^"]*"[^>]*>.*?</section>',
                          html_text, re.S)
        if not _pos:
            fails.append("合婚「盘面解读」章未渲染（缺 section.hh-pos）")
        else:
            _badpos = []
            for _i, _seg in enumerate(_pos, 1):
                if ("verdict-card" not in _seg or "vc-conclusion" not in _seg
                        or not re.search(r'class="[^"]*\bhh5-pt\b', _seg)):
                    _badpos.append(_i)
            if _badpos:
                fails.append(
                    "合婚「盘面解读」第 %s 节未按三段式渲染（须有术语解读结论卡 + 白话/提醒点判词格；"
                    "底稿每节补 **术语解读**：／**白话**：／**这条要提醒的地方**｜**这条给的做法**：）"
                    % "、".join(map(str, _badpos)))
    # 兜底外观硬门：任何兜底/未覆盖/裸列表/裸表/代码残留一律拒绝出报告，不得静默降级
    _shared_soup = None
    try:
        from bs4 import BeautifulSoup as _BS4
        _shared_soup = _BS4(html_text, "html.parser")
    except Exception:  # noqa: BLE001
        _shared_soup = None
    try:
        from util import report_art as _art
    except Exception:
        try:
            from libs.util import report_art as _art
        except Exception:
            _art = None
    if _art is not None:
        try:
            rep = _art.audit(html_text, soup=_shared_soup)
        except Exception as exc:  # pragma: no cover
            rep = None
            fails.append("Art 覆盖审计执行失败：%s" % exc)
        if rep is not None:
            if rep.get("fallback_blocks"):
                fails.append("命中兜底框 art-fallback ×%d（存在未登记块型，拒绝降级出报告）"
                             % rep["fallback_blocks"])
            if rep.get("uncovered_blocks"):
                fails.append("存在未覆盖顶层块 ×%d：%s" % (
                    len(rep["uncovered_blocks"]), "；".join(map(str, rep["uncovered_blocks"][:3]))))
            if rep.get("plain_lists"):
                fails.append("存在裸列表 ×%d：%s" % (
                    len(rep["plain_lists"]), "；".join(map(str, rep["plain_lists"][:3]))))
            if rep.get("bare_tables"):
                fails.append("存在裸表 ×%d：%s" % (
                    len(rep["bare_tables"]), "；".join(map(str, rep["bare_tables"][:3]))))
            if rep.get("leaks"):
                fails.append("正文存在代码残留：%s" % str(rep["leaks"])[:140])
    # 设计系统契约门：必需/禁止组件、令牌注入、语义键覆盖（组件级防漂移）
    try:
        from util import design_system as _ds
    except Exception:
        try:
            from libs.util import design_system as _ds
        except Exception:
            _ds = None
    if _ds is not None:
        try:
            ds_rep = _ds.audit_html(html_text, shufa, soup=_shared_soup)
        except Exception as exc:  # pragma: no cover
            ds_rep = {"ok": False, "fails": ["设计系统审计执行失败：%s" % exc]}
        if not ds_rep.get("ok", True):
            for f in ds_rep.get("fails") or []:
                fails.append("设计系统契约：%s" % f)
    # 内容契约门：厚解读 → typed blocks 的硬错误（缺章节 / 结构无法解析）
    try:
        from util import report_ir as _ir
    except Exception:
        try:
            from libs.util import report_ir as _ir
        except Exception:
            _ir = None
    if _ir is not None:
        try:
            ir_sum = _ir.audit_text(shufa, md_text)
            for e in ir_sum.get("errors") or []:
                fails.append("内容契约：%s" % e)
        except Exception as exc:  # pragma: no cover
            fails.append("内容契约校验失败：%s" % exc)
    body = html_text[html_text.find("</style>"):] if "</style>" in html_text else html_text
    # 「趋吉避凶 / 风险边界」版式硬门（2026-12-17）：对齐四份金标的最低下限，防输出漂移
    fails.extend(_gate_gold_layout(body, shufa))
    if "紫微" in str(shufa):
        forbidden = []
        for c in ("at-mosaic", "at-dossiers", "art-ledger", "chart-cols",
                  "ch-grid", "art-fallback"):
            if re.search(r'class="[^"]*\b' + re.escape(c) + r'(?=[\s")])', body):
                forbidden.append(c)
        if forbidden:
            fails.append("紫微报告出现通用兜底外观：%s（最低标准为 07_紫微.html / 07_紫薇02样例.html）"
                         % "、".join(forbidden))
        core = ("pn-ziwei", "zw-gloss", "zw-palaces", "zw-huaflow", "zw-flying",
                "zw-geju", "zw-daxian", "zw-impact")
        miss = [c for c in core
                if not re.search(r'class="[^"]*\b' + re.escape(c) + r'\b', body)]
        if miss:
            fails.append("紫微必需专属图鉴缺失：%s（最低标准为 07_紫微.html / 07_紫薇02样例.html）"
                         % "、".join(miss))
    # 金标最低产出标准（v1.18.0，用户定稿）：金标不是上限而是最低线——正文体量/章节/卡片/逐句白话/引文/专属模块
    # 任一低于该术金标基线（design-system/gold_minimums.json）即拒产，不得以「门禁全绿」代替「达到金标」。
    try:
        from util import gold_minimum as _gm
        _greport = _gm.check(html_text, shufa, root=_gm.skill_root())
        if not _greport.get("ok"):
            fails.append(_gm.message(_greport))
    except Exception as exc:  # pragma: no cover
        fails.append("金标最低产出标准校验执行失败：%s" % exc)
    if fails:
        raise ReportGateError("形制门未过：\n  · " + "\n  · ".join(fails))


def emit_from_source(shufa, src_path, out_prefix, question="", moment="", title=None, gate=False,
                     skeleton=None):
    """只读一份厚解读底稿（按 docs 写好的 Markdown）→ duan-v1 payload → 文档模型 → md/html。

    `gate=True`（cast.py 入口默认开启）：出报告前先过交付门——内容门 fcfv --strict（含骨架对拍）+
    形制门结构断言，不过即抛 `ReportGateError`、不落任何文件；`cast.py --no-gate` 显式放行。
    库内默认 False，避免测试与内部装配被迫走外部质检。
    """
    with open(src_path, encoding="utf-8") as f:
        text = f.read()
    if gate:
        _guard_no_overwrite(src_path, out_prefix)
        _gate_content(shufa, src_path, skeleton=skeleton)
    return emit(shufa, text, out_prefix, question=question, moment=moment, title=title,
                gate=gate)


# 内部质检附录 + 采信声明：写作者与校验器自检用，不面向读者，整段不进报告。
# 「字段总表」与「盘面字段全表」不同：前者是内部索引，后者是读者要看的盘面依据。
_DROP_SECTION_RE = re.compile(
    r"信号簇检查表|被否分支|复核三问|检索留痕|五率自评|字段矩阵|采信声明|读盘声明"
    r"|引用落实表|六条通道|通道与六档|字段落实|字段总表|脚本\s*(?:bug|问题)"
    r"|源码校准|引擎修正|起盘指纹|合规声明|评分计算过程|内部交付|交付备注"
    r"|交付自检|写作自检|起盘命令|实跑记录|附录", re.I)

# 段落、列表项或表格行若只是在交代代码与校验过程，整条不进入读者版。
# 不在全局替换里笼统删除「评分/校验」，以免误伤前事校验、评级解释等有效内容。
_INTERNAL_CONTENT_RE = re.compile(
    r"脚本\s*(?:bug|问题)|脚本(?:分段推理|内部|原始|两套口径)|源码校准|引擎修正|起盘指纹|内部交付|交付备注"
    r"|(?:^|[|｜\s])(?:判读)?(?:覆盖率|引用率)\s*(?:[|｜：:]|\d)"
    r"|^\s*统计\s*[：:]\s*\d+\s*项|统计\s*[：:]\s*\d+\s*项\s*[＝=]"
    r"|--(?:seed|multi|window|json|report-from)\b|schema=|paifa="
    r"|\b(?:lunar_python|sxtwl)\b|我的\s*KPI|项目方核对", re.I)
_CODE_BODY_RE = re.compile(
    r"(?m)^\s*(?:from\s+\w+\s+import\s|import\s+\w+|def\s+\w+\s*\(|"
    r"class\s+\w+\s*[(:]|print\s*\(|python\s+\S+|curl\s+\S+)|\bSELECT\s+.+\s+FROM\b", re.I)


def _block_plain(text):
    return html.unescape(re.sub(r"<[^>]+>|\*\*|__|`", "", str(text or ""))).strip()


def _internal_content(text):
    return bool(_INTERNAL_CONTENT_RE.search(_block_plain(text)))


def _clean_matrix_rows(rows):
    rows = _project_table(_drop_field_col(rows))
    if not rows:
        return []
    kept = [rows[0]]
    kept.extend(r for r in rows[1:] if not _internal_content(" ".join(r)))
    return kept if len(kept) > 1 else []


def _source_role(title):
    # 子串匹配，兼容底稿的「圈号 + 标题」格式。
    t = title or ""
    if t == "盘面事实" or "盘面事实" in t or "装卦" in t:
        return "facts"
    if "一眼摘要" in t or "结论摘要" in t or "一句话" in t or "命主概要" in t \
            or re.search(r"(?<!确)定性", t):
        return "summary"
    if "趋吉避凶" in t or "行动建议" in t or "行动清单" in t or "怎么用这份报告" in t:
        return "actions"
    if "应期" in t or "时间节奏" in t:
        return "timing"
    if "断语编译" in t or "典籍" in t or "原文" in t:
        return "quotes"
    if "白话" in t:
        return "baihua"
    return "custom"


def _drop_section(title):
    """只丢独立的内部质检章，保留「风险边界＋被否分支」这类混合章的有效部分。"""
    t = title or ""
    if re.search(r"风险边界|边界说明|行动建议|行动清单|怎么用这份报告|确定性标注|可信度说明|可信度", t):
        return False
    return bool(_DROP_SECTION_RE.search(t))


# 厚解读底稿的行内 Markdown → HTML（加粗/斜体/行内代码/链接）；
# 先剥内部层标签，避免被当成 <code> 包住留下空标签。
_LAYER_TAG_RE = re.compile(r"`?\[(代码|映照|原文推演|逻辑|规则推演)\]`?\s*")


def _md_inline(text):
    text = _LAYER_TAG_RE.sub("", text or "")
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for p in parts:
        if p.startswith("`") and p.endswith("`") and len(p) >= 2:
            out.append(f"<code>{html.escape(p[1:-1])}</code>")
        else:
            t = p
            t = re.sub(r"\*\*([^*]+?)\*\*", r"<b>\1</b>", t)
            t = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<i>\1</i>", t)
            t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', t)
            out.append(t)
    return "".join(out)


def _md_row_cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _drop_field_col(rows):
    """表格首列若是内部字段编号（F01…），整列剔除——那是写作者的盘面索引，不对读者展示。"""
    body = rows[1:] if len(rows) > 1 else []
    if body and all(re.fullmatch(r"F\d{2}", re.sub(r"<[^>]+>", "", r[0] or "").strip())
                    for r in body if r):
        return [r[1:] for r in rows]
    return rows


# 内部字段矩阵的分群逻辑（簇／通道／落段）是写作者归档用的，读者版一律不展示
_DROP_COLS = ("编号", "簇", "通道", "落段")
_RENAME_COLS = {"字段": "项目", "盘面值": "盘面事实", "程度": "影响", "依据与实跑": "依据"}


def _project_table(rows):
    """把「编号/字段/盘面值/簇/通道/程度/落段/说明」这类内部矩阵，投影成读者能用的四列。"""
    if not rows:
        return rows
    head = [re.sub(r"<[^>]+>", "", c or "").strip() for c in rows[0]]
    keep = [i for i, h in enumerate(head) if not any(k in h for k in _DROP_COLS)]
    if not keep or (len(keep) == len(head) and not any(h in _RENAME_COLS for h in head)):
        return rows
    out = []
    for ri, r in enumerate(rows):
        cells = []
        for i in keep:
            c = r[i] if i < len(r) else ""
            if ri == 0:
                c = _RENAME_COLS.get(re.sub(r"<[^>]+>", "", c or "").strip(), c)
            cells.append(c)
        out.append(cells)
    return out


_BOX_TOP = re.compile(r"^[┌┏]")
_BOX_BOT = re.compile(r"^[└┗]")
_BOX_MID = re.compile(r"^[├┠└┗]")
_BOX_EDGE = re.compile(r"^[│┃]")
_GODS = ("值符", "螣蛇", "太阴", "六合", "白虎", "玄武", "九地", "九天")


def _split_diagram(raw):
    """字符画 → {head, text, foot}：框前是标题，框内是盘面，框后是注脚。"""
    lines = (raw or "").split("\n")
    top = next((i for i, ln in enumerate(lines) if _BOX_TOP.match(ln.strip())), None)
    if top is None:
        return {"head": "", "text": raw, "foot": []}
    bot = next((i for i in range(len(lines) - 1, top - 1, -1)
                if _BOX_MID.match(lines[i].strip())), top)
    head = "　".join(x.strip() for x in lines[:top] if x.strip())
    foot = [x.strip() for x in lines[bot + 1:] if x.strip()]
    # 图下的「F 编号：…」是字段索引，读者版不留
    foot = [x for x in foot if not re.match(r"^\s*\**F\s*编号", x)]
    return {"head": head, "text": "\n".join(lines[top:bot + 1]), "foot": foot}


def _palace_cell(lines):
    """单宫六层（宫名／门／星／神／天地盘干／四害）→ 结构化字段。"""
    ls = [x for x in (lines or []) if x and x not in ("·", "—", "-")]
    if not ls:
        return None
    rest = ls[1:]
    taken = set()

    def take(pred):
        for x in rest:
            if x not in taken and pred(x):
                taken.add(x)
                return x
        return ""

    gate = take(lambda x: x.endswith("门"))
    star = take(lambda x: x.startswith("天") or x.startswith("芮禽"))
    god = take(lambda x: x in _GODS)
    gan = take(lambda x: bool(re.search(r"[/／]", x)))
    mark = take(lambda x: bool(re.search(r"[○◇✕×]", x)))
    tone = ""
    if any("🔴" in x for x in rest):
        tone = "xiong"
    elif any("🟢" in x for x in rest):
        tone = "ji"
    return {"name": ls[0], "gate": gate, "star": star, "god": god, "gan": gan,
            "mark": mark, "tone": tone, "other": [x for x in rest if x not in taken]}


def _parse_grid(raw):
    """3×3 方框字符画 → 九宫格；不是九宫布局的一律返回 None（保留原字符画）。"""
    lines = (raw or "").split("\n")
    top = next((i for i, ln in enumerate(lines) if _BOX_TOP.match(ln.strip())), None)
    if top is None:
        return None
    bot = next((i for i in range(len(lines) - 1, top - 1, -1)
                if _BOX_BOT.match(lines[i].strip())), None)
    if bot is None:
        return None
    block = lines[top:bot + 1]
    if block[0].count("┬") != 2:
        return None
    groups, cur = [], []
    for ln in block[1:]:
        s = ln.strip()
        if _BOX_MID.match(s):
            if cur:
                groups.append(cur)
                cur = []
            continue
        if not _BOX_EDGE.match(s):
            continue
        cells = [c.strip() for c in ln.split("│")[1:-1]]
        if len(cells) == 3:
            cur.append(cells)
    if cur:
        groups.append(cur)
    if (len(groups) != 3 or any(len(g) != len(groups[0]) for g in groups)
            or len(groups[0]) < 3):
        return None
    grid = [[_palace_cell([ln[ci] for ln in g]) for ci in range(3)] for g in groups]
    if not any(c for row in grid for c in row):
        return None
    return {"cells": grid, "cap": "",
            "foot": [x.strip() for x in lines[bot + 1:] if x.strip()]}


# ==================== 盘面字符画 → 结构化盘图 ====================
# 字符画只是底稿的「排盘草图」，不能直接给读者看。这里按术法把草图解析成结构化盘图：
# 卡阵（宫/柱/卦）、爻盘、六宫环、十六宫环、时辰条、对照表。解析失败才退回原字符画。

_ART_EDGE = ("│", "┃")
_ART_SEP_RE = re.compile(r"^[├┠└┗]")
_YAO_POS = ("上爻", "五爻", "四爻", "三爻", "二爻", "初爻")
_SHEN6 = ("青龙", "白虎", "朱雀", "玄武", "勾陈", "腾蛇", "螣蛇")
_LIUQIN_RE = re.compile(r"^(父母|兄弟|子孙|妻财|官鬼)([甲乙丙丁戊己庚辛壬癸][\u4e00-\u9fa5])?$")
_MARK_RE = re.compile(r"世|应|空|破|冲|刑|墓|暗动|伏|飞|进|退|合|临日建|回头")
_BRANCH = "子丑寅卯辰巳午未申酉戌亥"


def _art_find_box(lines):
    top = next((i for i, ln in enumerate(lines) if ln.strip().startswith(("┌", "┏"))), None)
    if top is None:
        return None
    bot = next((i for i in range(len(lines) - 1, top - 1, -1)
                if lines[i].strip().startswith(("└", "┗"))), None)
    return (top, bot) if bot is not None else None


def _art_segments(line):
    """内容行 → [(起始字符偏移, 文本, 原始段长)]；尾部空段丢弃。"""
    out, off = [], 0
    for k, p in enumerate(line.split("│")):
        if k:
            out.append((off, p.strip(), len(p)))
        off += len(p) + 1
    while out and not out[-1][1]:
        out.pop()
    return out


def _art_rule_cols(rule):
    return 1 + sum(1 for ch in rule if ch in "┬┼┴┷")


def _art_bands(raw):
    """方框字符画 → {head, bands:[{rule, lines}], foot}。"""
    lines = (raw or "").split("\n")
    fb = _art_find_box(lines)
    if not fb:
        return None
    top, bot = fb
    head = "".join(ch for ch in lines[top].strip()
                   if ch not in "─┌┐┬┴┼├┤└┘┏┓┗┛ ").strip()
    bands, cur, rule = [], None, lines[top]
    for ln in lines[top + 1:bot + 1]:
        s = ln.strip()
        if not s:
            continue
        if _ART_SEP_RE.match(s):
            if cur and cur["lines"]:
                bands.append(cur)
            cur, rule = None, s
            continue
        if not s.startswith(_ART_EDGE):
            continue
        if cur is None:
            cur = {"rule": rule, "lines": []}
        cur["lines"].append(s)
    if cur and cur["lines"]:
        bands.append(cur)
    foot = [x.strip() for x in lines[bot + 1:] if x.strip()]
    return {"head": head, "bands": bands, "foot": foot}


def _band_matrix(band, n=None):
    """一条带 → {n, rows}；rows 里每格带 col 与 span。

    字符画的竖线位置常与顶边不对齐（手画宽度不一），所以列数与内容段数不等时，
    按各段原始宽度占整行宽度的比例推列位与跨度，而不是按竖线绝对位置硬对。
    n 给定时按整盘的列数推列位（紫微/七政的 4×4 环里，中宫那一行只有 3 段，
    但必须对齐到 4 列，否则整盘会错位）。
    """
    rows = [_art_segments(ln) for ln in band["lines"]]
    rows = [r for r in rows if r]
    if not rows:
        return None
    n = n or max([_art_rule_cols(band["rule"])] + [len(r) for r in rows])
    grid = []
    for r in rows:
        if len(r) == n:
            grid.append([{"col": i, "span": 1, "text": t} for i, (_, t, _w) in enumerate(r)])
            continue
        total = sum(x[2] for x in r) or 1
        out, pos = [], 0
        for _, t, w in r:
            col = int(round(pos / total * n))
            span = max(1, int(round(w / total * n)))
            out.append({"col": col, "span": span, "text": t})
            pos += w
        for i, c in enumerate(out):
            nxt = out[i + 1]["col"] if i + 1 < len(out) else n
            c["col"] = max(0, min(c["col"], max(0, n - 1)))
            c["span"] = max(1, min(n - c["col"], nxt - c["col"]))
        if out:
            out[-1]["span"] = max(1, n - out[-1]["col"])
        grid.append(out)
    return {"n": n, "grid": grid}


def _split_cells(text):
    """面板行 → 单元格：按 2 个以上空白（含全角）切分。"""
    return [x for x in re.split(r"\s{2,}|　+", (text or "").strip()) if x]


def _panel_groups(bands):
    """单列表格带 → [{title, rows:[{label, vals}]}]；行内多列按空白切。"""
    groups = []
    for b in bands:
        texts = [re.sub(r"^[│┃]\s*|\s*[│┃]$", "", ln).strip() for ln in b["lines"]]
        texts = [_clean_art_cell(t) for t in texts if t]
        if not texts:
            continue
        rows, title = [], ""
        if len(texts) > 1 and len(_split_cells(texts[0])) == 1 and not re.search(r"[：:→]", texts[0]) \
                and len(texts[0]) <= 26 and re.search(r"[（(·]|^[\u4e00-\u9fa5]{2,8}$", texts[0]):
            title, texts = texts[0], texts[1:]
        for t in texts:
            cells = _split_cells(t)
            if not cells:
                continue
            if len(cells) == 1:
                rows.append({"label": "", "vals": cells})
            else:
                rows.append({"label": cells[0], "vals": cells[1:]})
        if rows:
            groups.append({"title": title, "rows": rows})
    return groups


def _clean_art_cell(t):
    """剥掉盘面行里的框线与内部字段编号（F03 之类），只留人看得懂的取值。"""
    t = re.sub(r"F\d{2}(?:\s*[/／–—-]\s*F?\d{2})*", " ", t or "")
    return t.replace("│", " ").replace("┃", " ").strip()


def _yao_block(raw, lines, foot):
    """六爻盘：行式（上爻/五爻/…）与列式（上 五 四 三 二 初）两种画法都还原成爻盘。"""
    yaos = []
    texts = [re.sub(r"^[│┃]\s*|\s*[│┃]$", "", ln.strip()) for ln in lines]
    # 列式：一行六个爻位，下一行爻画，再下两行六亲/标注
    for i, t in enumerate(texts):
        toks = t.split()
        if len(toks) == 6 and all(x in ("上", "五", "四", "三", "二", "初") for x in toks):
            glyphs = _split_cells(texts[i + 1]) if i + 1 < len(texts) else []
            lq = re.sub(r"F\d{2}", " ", texts[i + 2]).split() if i + 2 < len(texts) else []
            mk = re.sub(r"F\d{2}", " ", texts[i + 3]).split() if i + 3 < len(texts) else []
            for j, pos in enumerate(toks):
                g = glyphs[j] if j < len(glyphs) else ""
                yaos.append({
                    "pos": pos + "爻",
                    "glyph": "broken" if re.search(r"[━─]\s+[━─]", g) else "solid",
                    "lq": lq[j] if j < len(lq) else "",
                    "shen": "",
                    "marks": [mk[j]] if j < len(mk) and re.search(_MARK_RE, mk[j]) else [],
                })
            break
    if not yaos:
        for t in texts:
            if not re.search(r"[━─]", t):
                continue
            pos = next((p for p in _YAO_POS if p in t), "")
            if not pos:
                continue
            glyph = "broken" if re.search(r"[━─]\s+[━─]", t) else "solid"
            rest = t.replace(pos, " ")
            rest = re.sub(r"[━─]+", " ", rest)
            toks = [x for x in re.split(r"[\s　]+", rest) if x]
            shen = next((x for x in toks if x in _SHEN6), "")
            lq = next((x for x in toks if _LIUQIN_RE.match(x)), "")
            if lq and re.fullmatch(r"父母|兄弟|子孙|妻财|官鬼", lq):
                k = toks.index(lq)
                if k + 1 < len(toks) and re.fullmatch(r"[甲乙丙丁戊己庚辛壬癸][\u4e00-\u9fa5]", toks[k + 1]):
                    lq += toks[k + 1]
            marks = [x for x in toks
                     if x not in (shen, lq) and _MARK_RE.search(x) and not re.match(r"^[○●▲★]", x)]
            yaos.append({"pos": pos, "glyph": glyph, "lq": lq, "shen": shen,
                         "marks": marks[:3]})
    if not yaos:
        return None
    order = {p: i for i, p in enumerate(_YAO_POS)}
    yaos.sort(key=lambda x: order.get(x["pos"], 9))
    title = ""
    for t in texts:
        if re.search(r"[卦为]", t) and not re.search(r"[━─]", t) and len(t) <= 30:
            title = t
            break
    return {"type": "chart_yao", "title": title or "六爻盘", "yaos": yaos, "foot": foot}


def _pillar_block(bands, foot):
    """八字四柱：表头带（年柱/月柱/…）+ 数据带 → 四张柱卡。"""
    names, rows = [], []
    for b in bands:
        m = _band_matrix(b)
        if not m:
            continue
        if len(m["grid"]) == 1 and m["n"] >= 2:
            names = [c["text"] for c in m["grid"][0]]
            continue
        rows.extend(m["grid"])
    if not rows:
        return None
    labels = ["干支", "十神", "藏干", "地势", "纳音", "空亡"]
    for f in foot:
        mm = re.search(r"读法[：:]\s*(.+)", f)
        if mm:
            got = re.findall(r"\d\s*([\u4e00-\u9fa5]{2,4})", mm.group(1))
            if len(got) >= 3:
                labels = got
    cols = len(rows[0])
    cells = []
    for i in range(cols):
        vals = [(r[i]["text"] if i < len(r) else "") for r in rows]
        vals = [v for v in vals if v]
        if not vals:
            continue
        hero = vals[0]
        lines = [{"k": labels[j + 1] if j + 1 < len(labels) else "", "v": v}
                 for j, v in enumerate(vals[1:])]
        cells.append({"span": 1, "name": names[i] if i < len(names) else "",
                      "hero": hero, "lines": lines})
    if not cells:
        return None
    return {"type": "chart_cols", "title": "", "cols": len(cells), "cells": cells,
            "foot": foot, "kind": "pillar"}


def _palace_block(bands, foot, shufa):
    """紫微／七政：4×4 环，中宫合并格 → 逐宫卡（含合并跨度）。"""
    cols = 0
    for b in bands:
        cols = max(cols, _art_rule_cols(b["rule"]))
        for ln in b["lines"]:
            cols = max(cols, len(_art_segments(ln)))
    cols = max(cols, 1)
    cells = []
    for bi, b in enumerate(bands):
        m = _band_matrix(b, n=cols)
        if not m:
            continue
        first = m["grid"][0]
        names = [c["text"] for c in first]
        for ci, c in enumerate(first):
            name = names[ci] if ci < len(names) else ""
            lines = []
            for r in m["grid"][1:]:
                hit = next((x for x in r if x["col"] == c["col"]), None)
                if hit and hit["text"]:
                    lines.append({"k": "", "v": hit["text"]})
            # 中宫＝第二环带里跨列的那一格（紫微「五行局」／七政「命宫 巳」）
            center = bool(bi == 1 and c["col"] == 1 and c["span"] >= 2)
            cells.append({"span": c["span"], "name": name, "hero": "", "lines": lines,
                          "center": center})
    if not cells:
        return None
    return {"type": "chart_cols", "title": "", "cols": cols, "cells": cells,
            "foot": foot, "kind": "palace"}


def _gua_block(bands, foot):
    """梅花五卦：本卦/互卦/变卦/错卦/综卦 逐卦卡。"""
    cells = []
    for b in bands:
        m = _band_matrix(b)
        if not m:
            continue
        first = m["grid"][0]
        for ci, c in enumerate(first):
            lines = [{"k": "", "v": r[ci]["text"]} for r in m["grid"][1:] if ci < len(r)]
            cells.append({"span": 1, "name": c["text"], "hero": "", "lines": lines})
    if not cells:
        return None
    return {"type": "chart_cols", "title": "", "cols": len(cells), "cells": cells,
            "foot": foot, "kind": "gua"}


def _compare_block(bands, foot):
    """合婚对照：行内三列（项/男/女）→ 两造对照表。

    旧版骨架曾输出四列横排（年柱｜月柱｜日柱｜时柱，男一行、女一行），
    这里兜底转置成两列纵排，避免把四柱误读成「月柱/日柱」两对；
    新骨架统一输出模板的两列纵排 + 三行对看 + 两行六维 + 合计。
    """
    def cells_of(t):
        parts = [p.strip() for p in t.split("│") if p.strip()]
        if len(parts) <= 1:
            parts = _split_cells(t)
        return parts

    rows, head = [], []
    for gi, b in enumerate(bands):
        texts = [re.sub(r"^[│┃]\s*|\s*[│┃]$", "", ln).strip() for ln in b["lines"]]
        texts = [_clean_art_cell(t) for t in texts if t]
        for t in texts:
            cells = cells_of(t)
            if len(cells) == 2 and gi == 0 and not head:
                head = cells
                continue
            if len(cells) >= 2:
                rows.append(cells)
            elif cells:
                rows.append([cells[0]])
    if len(rows) < 3:
        return None

    # 旧四列横排兜底：首行「年柱/月柱/日柱/时柱」+ 男行 + 女行 → 逐柱转置
    if (len(rows[0]) == 4
            and all(re.match(r"^[年月日时]柱?$", c.strip()) for c in rows[0])
            and any(len(r) >= 4 and r[0].startswith("男") for r in rows[1:])
            and any(len(r) >= 4 and r[0].startswith("女") for r in rows[1:])):
        mrow = next(r for r in rows[1:] if len(r) >= 4 and r[0].startswith("男"))
        frow = next(r for r in rows[1:] if len(r) >= 4 and r[0].startswith("女"))
        head_cells = rows[0]
        rows = []
        for i, h in enumerate(head_cells):
            pos = re.sub(r"柱$", "", h.strip())
            mv = re.sub(r"^男\s*", "", mrow[i].strip())
            fv = re.sub(r"^女\s*", "", frow[i].strip())
            rows.append([pos, mv, fv])
        head = ["男", "女"]

    width = max(len(r) for r in rows)
    return {"type": "chart_table", "title": "", "head": ([""] + head) if head else [],
            "rows": [r + [""] * (width - len(r)) for r in rows], "foot": foot}


_LXL = ("大安", "留连", "速喜", "赤口", "小吉", "空亡")


def _wheel_block(bands, foot, raw):
    """小六壬：六宫环 + 月/日/时/落 四步落宫。"""
    found = {}
    for name in _LXL:
        m = re.search(name + r"（([^）]*)）", raw)
        if m:
            found[name] = m.group(1)
        elif name in raw:
            found[name] = ""
    if len(found) < 4:
        return None
    route = []
    for key, label in (("月", "月宫"), ("日", "日宫"), ("时", "时宫"), ("落", "落宫")):
        m = re.search(key + r"[^\n]{0,6}→\s*(" + "|".join(_LXL) + ")", raw)
        if m:
            route.append({"step": label, "palace": m.group(1),
                          "main": bool(re.search(key + r"[^\n]{0,6}→\s*" + m.group(1) + r"\s*★", raw))})
    items = [{"name": n, "attr": found.get(n, ""),
              "roles": [r["step"] for r in route if r["palace"] == n]} for n in _LXL]
    return {"type": "chart_wheel", "title": "", "items": items, "route": route, "foot": foot}


_TAIYI_RING = [
    ["巽", "巳", "午", "未", "坤"],
    ["辰", None, None, None, "申"],
    ["卯", None, None, None, "酉"],
    ["寅", None, None, None, "戌"],
    ["艮", "丑", "子", "亥", "乾"],
]


def _ring_block(foot, raw):
    """太乙十六宫：按标准环位重建，落宫符号从注脚取（字符画本身对不齐，不作依据）。"""
    if "太乙" not in raw:
        return None
    plain = " ".join(foot)
    marks = {}
    for name in ("太乙", "文昌", "始击", "计神", "天乙"):
        m = re.search(name + r"[^\n，。；]{0,8}?（?([乾坤艮巽子丑寅卯辰巳午未申酉戌亥])", plain)
        if m:
            marks.setdefault(m.group(1), []).append(name)
    if "太乙" not in sum(marks.values(), []):
        return None
    cells = []
    for row in _TAIYI_RING:
        for x in row:
            cells.append({"name": x or "", "marks": marks.get(x, [])} if x else None)
    return {"type": "chart_ring", "title": "太乙十六宫", "cells": cells, "foot": foot}


def _hours_block(bands, foot):
    """择日：十二时辰吉凶条。"""
    texts = []
    for b in bands:
        for ln in b["lines"]:
            texts.append(_clean_art_cell(re.sub(r"^[│┃]\s*|\s*[│┃]$", "", ln.strip())))
    hour_line = next((t for t in texts if t.startswith("时辰")), "")
    mark_line = next((t for t in texts if re.match(r"^吉凶", t)), "")
    if not hour_line or not mark_line:
        return None
    # 容忍「吉凶」行尾的括注（如「（F12–F23）」），避免尾注吞掉最后一个 mark 导致整块盘图降级
    mark_line = re.sub(r"[（(][^）)]*[）)]", " ", mark_line)
    names = [x for x in hour_line.replace("时辰", " ").split() if x]
    marks = [x for x in mark_line.replace("吉凶", " ").split() if x]
    if len(names) < 8 or len(marks) != len(names):
        return None
    return {"type": "chart_hours", "title": "",
            "items": [{"name": n, "mark": m} for n, m in zip(names, marks)], "foot": foot}


def _num_list_block(raw):
    """①②③ 编号块（天文占的象目清单）→ 编号卡片。"""
    items, cur = [], None
    for ln in (raw or "").split("\n"):
        s = ln.strip()
        if not s:
            continue
        m = re.match(r"^([①-⑳])\s*(.+)$", s)
        if m:
            cur = {"no": m.group(1), "head": m.group(2).strip(), "lines": []}
            items.append(cur)
        elif cur is not None:
            cur["lines"].append(s)
    if len(items) < 3:
        return None
    return {"type": "chart_list", "items": items}


_PAN_CAP_BY_SHUFA = (
    ("紫微", "紫微命盘"), ("七政", "七政星盘"), ("太乙", "太乙十六宫"),
    ("奇门", "奇门九宫盘"), ("风水", "九宫飞星盘"), ("八字", "四柱盘"),
    ("合婚", "两造对照"), ("择日", "十二时辰吉凶"), ("梅花", "卦盘"),
    ("小六壬", "六宫盘"), ("六爻", "六爻盘"), ("大六壬", "课盘"),
    ("金口诀", "四位盘"), ("射覆", "卦盘"), ("失物", "寻物盘"),
    ("测字", "字象盘"), ("相术", "形相盘"),
)

_PAN_CAP_BY_KIND = {
    "yao": "六爻盘", "pillar": "四柱盘", "palace": "命盘", "gua": "卦盘",
    "wheel": "六宫盘", "ring": "宫位环", "compare": "两造对照",
    "hours": "时辰吉凶", "palace3": "九宫盘",
}


def _pan_cap(shufa, mode):
    """盘图题头：底稿没写标题时，按术法给一个能读的名字，避免盘图变成无名图。"""
    for key, cap in _PAN_CAP_BY_SHUFA:
        if key in (shufa or ""):
            return cap
    return _PAN_CAP_BY_KIND.get(mode or "", "盘面")


def _art_block(raw, shufa):
    """字符画 → 结构化盘图块；无法结构化时返回 None（调用方保留原字符画）。"""
    sf = shufa or ""
    info = _art_bands(raw)
    if info is None:
        # 无边框的纯爻画（如「震为雷 本卦/变卦」）
        if len(re.findall(r"[━─]", raw)) >= 6 and "爻" in raw:
            return _yao_block(raw, raw.split("\n"), [])
        return None
    bands, foot, head = info["bands"], info["foot"], info["head"]
    if not bands:
        return None
    mode = "auto"
    if "六爻" in sf or "其他" in sf:
        mode = "yao"
    elif "合婚" in sf:
        mode = "compare"
    elif "八字" in sf:
        mode = "pillar"
    elif "紫微" in sf or "七政" in sf:
        mode = "palace"
    elif "梅花" in sf:
        mode = "gua"
    elif "小六壬" in sf:
        mode = "wheel"
    elif "太乙" in sf:
        mode = "ring"
    elif "择日" in sf:
        mode = "hours"
    elif "奇门" in sf or "风水" in sf:
        mode = "palace3"

    made = None
    if mode == "yao":
        made = _yao_block(raw, [ln for b in bands for ln in b["lines"]], foot)
    elif mode == "pillar":
        made = _pillar_block(bands, foot)
    elif mode == "palace":
        made = _palace_block(bands, foot, sf)
    elif mode == "gua":
        made = _gua_block(bands, foot)
    elif mode == "wheel":
        made = _wheel_block(bands, foot, raw)
    elif mode == "ring":
        made = _ring_block(foot, raw)
    elif mode == "compare":
        made = _compare_block(bands, foot)
    elif mode == "hours":
        made = _hours_block(bands, foot)

    if made:
        made.setdefault("kind", mode)
        made["cap"] = head or _pan_cap(sf, mode)
        return made

    # 兜底：多列且各带列数一致的 → 卡阵；否则 → 属性面板
    mats = [(b, _band_matrix(b)) for b in bands]
    mats = [(b, m) for b, m in mats if m]
    if not mats:
        return None
    cols = max(m["n"] for _, m in mats)
    if cols >= 3 and all(m["n"] == cols for _, m in mats):
        cells = []
        for b, m in mats:
            first = m["grid"][0]
            for ci, c in enumerate(first):
                lines = [{"k": "", "v": r[ci]["text"]} for r in m["grid"][1:] if ci < len(r)]
                cells.append({"span": c["span"], "name": c["text"], "hero": "", "lines": lines})
        return {"type": "chart_cols", "title": "", "cap": head or _pan_cap(sf, "auto"),
                "cols": cols, "cells": cells, "foot": foot, "kind": "auto"}
    groups = _panel_groups(bands)
    if not groups:
        return None
    return {"type": "chart_panel", "title": "", "cap": head or _pan_cap(sf, "panel"),
            "groups": groups, "foot": foot}


def _md_blocks(lines, shufa=""):
    """Markdown 厚解读底稿段内解析 → 报告组件块（text 已是行内 HTML，渲染端不再转义）。"""
    blocks, i, n = [], 0, len(lines)
    while i < n:
        s = lines[i].strip()
        if not s:
            i += 1
            continue

        # 代码围栏（九宫字符画等）
        if _MD_FENCE_RE.match(s):
            body = []
            i += 1
            while i < n and not _MD_FENCE_RE.match(lines[i].strip()):
                body.append(lines[i])
                i += 1
            i += 1  # 跳过结束围栏
            raw = "\n".join(body)
            if _CODE_BODY_RE.search(raw):
                continue
            grid = _parse_grid(raw)
            chart = None if grid else _art_block(raw, shufa)
            if grid:
                grid["cap"] = grid.get("cap") or _pan_cap(shufa, "palace3")
                blocks.append({"type": "palace_grid", "raw": raw, "md": True, **grid})
            elif chart:
                chart.update({"raw": raw, "md": True})
                blocks.append(chart)
            elif re.search(r"[┌┏│]", raw):
                blocks.append({"type": "diagram", "raw": raw, "md": True,
                               **_split_diagram(raw)})
            elif _num_list_block(raw):
                blocks.append(dict(_num_list_block(raw), raw=raw, md=True))
            else:
                blocks.append({"type": "code", "raw": raw, "text": raw, "md": True})
            continue

        # Markdown 表格：表头行 + 分隔行
        if s.startswith("|") and i + 1 < n and _MD_TABLE_SEP_RE.match(lines[i + 1].strip()):
            rows = [[_md_inline(c) for c in _md_row_cells(s)]]
            i += 2  # 跳过表头与分隔行
            while i < n and lines[i].strip().startswith("|"):
                rows.append([_md_inline(c) for c in _md_row_cells(lines[i].strip())])
                i += 1
            rows = _clean_matrix_rows(rows)
            if rows:
                blocks.append({"type": "matrix", "rows": rows,
                               "header": True, "md": True})
            continue

        # 引用块（典籍原文等）
        if s.startswith(">"):
            body = []
            while i < n and lines[i].strip().startswith(">"):
                body.append(re.sub(r"^>\s?", "", lines[i]).rstrip())
                i += 1
            joined = "\n".join(body)
            # 读盘声明 / 本段采信 / 实跑参数 是写作者的自检元信息（字段编号、种子命令），
            # 整块不对读者展示
            if re.search(r"读盘声明|本段采信|另读未采信|本段不采信|实跑|--seed|--multi|"
                         r"--window|可复现|种子", joined) or _internal_content(joined):
                continue
            blocks.append({"type": "blockquote", "text": _md_inline(joined), "md": True})
            continue

        # 段内子标题
        mdh = _md_head(s)
        if mdh and mdh[0] >= 3:
            if _drop_section(mdh[1]):
                # 内部质检子节：整节跳过，直到同级或更高级标题
                lvl = mdh[0]
                i += 1
                while i < n:
                    nxt = _md_head(lines[i].strip())
                    if nxt and nxt[0] <= lvl:
                        break
                    i += 1
                continue
            blocks.append({"type": "subheading", "text": _md_inline(mdh[1]),
                           "level": mdh[0], "md": True})
            i += 1
            continue

        # 水平线
        if re.match(r"^(-{3,}|\*{3,}|_{3,})\s*$", s):
            i += 1
            continue

        # 列表
        if re.match(r"^([-*+]|\d+\.)\s+", s):
            items = []
            while i < n:
                lm = re.match(r"^([-*+]|\d+\.)\s+(.*)$", lines[i].strip())
                if not lm:
                    break
                items.append(_md_inline(lm.group(2)))
                i += 1
            # 「F 编号对照」条目是写作者的字段索引，不进读者版
            items = [x for x in items
                     if not re.match(r"^\s*\**F\s*编号", re.sub(r"<[^>]+>", "", x))
                     and not _internal_content(x)]
            if items:
                blocks.append({"type": "list", "items": items, "md": True})
            continue

        # 段落：合并连续普通行
        body = []
        while i < n:
            s2 = lines[i].strip()
            if not s2:
                break
            if (_MD_FENCE_RE.match(s2) or _md_head(s2) or s2.startswith(">")
                    or re.match(r"^([-*+]|\d+\.)\s+", s2)
                    or re.match(r"^(-{3,}|\*{3,}|_{3,})\s*$", s2)
                    or (s2.startswith("|") and i + 1 < n
                        and _MD_TABLE_SEP_RE.match(lines[i + 1].strip()))):
                break
            body.append(s2)
            i += 1
        text = " ".join(body)
        # 「图后三行（强制）」是写作提示；「F 编号对照」是字段索引——都不进读者版
        if re.fullmatch(r"\**图后三行（强制）\**\s*[：:]?", text.strip()):
            continue
        if re.match(r"^\s*\**F\s*编号", text):
            continue
        # 采信/未采信清单（哪怕是段落形态）也是写作者自检，不进读者版
        if re.search(r"读盘声明|采信声明|另读未采信", re.sub(r"<[^>]+>", "", text)) \
                or _internal_content(text):
            continue
        blocks.append({"type": "paragraph", "text": _md_inline(text), "md": True})
    return blocks


def _md_head(line):
    """识别 Markdown 标题行，返回 (level, text) 或 None。"""
    m = _MD_HEAD_RE.match((line or "").strip())
    if not m:
        return None
    return len(m.group(1)), m.group(2).strip()


def _is_markdown_draft(text):
    """判断输入是否为 Markdown 厚解读底稿（含 # 级标题行）。"""
    return bool(re.search(r"(?m)^#{1,4}\s+\S", text or ""))


def source_sections(text, shufa=""):
    """把厚解读底稿编译成报告章节模型：`##` 切大段，段内由 `_md_blocks` 解析为组件。"""
    raw_text = (text or "").replace("\r\n", "\n")
    sections, current = [], None
    seen_roles = set()
    for raw in raw_text.split("\n"):
        stripped = raw.strip()
        mdh = _md_head(stripped)
        if mdh:
            level, mtext = mdh
            if level == 1:
                continue          # 文档大标题交给封面，正文不重复
            if level == 2:
                if _drop_section(mtext):
                    current = None
                    continue
                role = _source_role(mtext)
                # 「③ 原文」「④ 原文解读」本来就分属同一件事的两半：合并成一个 H2，
                # 后段以原题作子节（原文在上、逐句解读在下），读者不用来回翻两段。
                if role == "quotes" and role in seen_roles:
                    prev = next((s for s in sections if s.get("role") == "quotes"), None)
                    if prev is not None:
                        prev["lines"].append(f"### {mtext}")
                        current = prev
                        continue
                # 同 role 多个底稿段：首段保留 role（供骨架去重与 check_sections 命中），
                # 后续段降为 custom 显示原始标题，避免渲染出同名 H2。
                if role != "custom" and role in seen_roles:
                    role = "custom"
                else:
                    seen_roles.add(role)
                current = {"title": mtext, "role": role, "lines": [], "md": True}
                sections.append(current)
                continue
        if current is None:
            # 首个 ## 大段之前的元信息（占时/问事/来源声明）已在封面体现，不单独成段。
            continue
        current["lines"].append(raw.rstrip())
    for sec in sections:
        sec["blocks"] = _md_blocks(sec.pop("lines"), shufa)
    sections = [s for s in sections if s["blocks"]]
    # 兜底：未识别出「盘面事实」段时，令第一段承担 facts，避免报告缺段拒产。
    if sections and not any(s["role"] == "facts" for s in sections):
        sections[0]["role"] = "facts"
        sections[0]["title"] = "盘面事实"
    return sections


# 各术封面后的「盘眼」不是同一套通用字段：只把本术真正承重的盘面前置。
# 每项为（对读者显示的名称，底稿字段名匹配式）；值仍从底稿取，不另行推算。
_ESSENCE_SPECS = {
    "六爻": [("世应", r"^世应$|^世爻"), ("用神", r"^用神"), ("动爻", r"^动爻|^动变"),
             ("变卦", r"变卦"), ("卦性", r"特殊卦象|六冲")],
    "梅花": [("体用", r"体用关系|^体用"), ("体卦", r"^体卦"), ("用卦", r"^用卦"),
             ("互卦", r"^互卦"), ("变卦", r"^变卦")],
    "小六壬": [("月宫", r"^月宫"), ("日宫", r"^日宫"), ("时宫", r"^时宫"),
               ("落宫", r"最终落宫|^落宫$")],
    "大六壬": [("月将", r"月将"), ("四课", r"^四课"), ("三传", r"^三传"),
               ("课体", r"课体|课名")],
    "奇门": [("值符", r"^值符"), ("值使", r"^值使"), ("用神", r"^用神"),
             ("空亡", r"空亡|旬空"), ("反吟", r"反吟")],
    "八字": [("日主", r"^日主"), ("旺衰", r"旺衰|身强|身弱"), ("喜忌", r"喜忌|喜用|忌神"),
             ("大运", r"大运|当前运"), ("格局", r"^格局|特殊格局")],
    "紫微": [("命宫", r"^命宫"), ("身宫", r"^身宫"), ("五行局", r"五行局"),
             ("四化", r"四化"), ("大限", r"大限")],
    "紫微斗数": [("命宫", r"^命宫"), ("身宫", r"^身宫"), ("五行局", r"五行局"),
                 ("四化", r"四化"), ("大限", r"大限")],
    "七政四余": [("命宫", r"^命宫"), ("身宫", r"^身宫"), ("命主", r"命主|命宫主星"),
                 ("庙陷", r"庙陷|庙旺|落陷|七政庙旺"), ("大限", r"大限")],
    "金口诀": [("人元", r"^人元"), ("贵神", r"^贵神"), ("将神", r"^将神"),
               ("地分", r"^地分"), ("用爻", r"用爻")],
    "择日": [("建除", r"^建除"), ("黄道", r"黄道"), ("值神", r"值神"),
             ("宜忌", r"^宜忌|当日宜忌"), ("候选日", r"候选日|首选日|次选日")],
    "风水": [("坐向", r"坐向"), ("命卦", r"命卦"), ("宅型", r"宅型|宅命"),
             ("游年", r"游年"), ("飞星", r"飞星|流年星")],
    "投资占验": [("方向", r"^方向|综合方向"), ("评级", r"^评级|综合评级"),
                 ("置信", r"置信"), ("时间窗", r"时间窗|观察窗|窗口")],
    "太乙神数": [("局式", r"局式|局数"), ("主算", r"^主算"), ("客算", r"^客算"),
                 ("定算", r"^定算"), ("太乙落宫", r"太乙落宫|太乙.*宫")],
    "太乙": [("局式", r"局式|局数"), ("主算", r"^主算"), ("客算", r"^客算"),
             ("定算", r"^定算"), ("太乙落宫", r"太乙落宫|太乙.*宫")],
    "合婚": [("总分", r"总分|综合分"), ("男方", r"男方|男命"), ("女方", r"女方|女命"),
             ("日柱", r"日柱"), ("互补", r"互补")],
    "八字合婚": [("总分", r"总分|综合分"), ("男方", r"男方|男命"), ("女方", r"女方|女命"),
                 ("日柱", r"日柱"), ("互补", r"互补")],
    "射覆": [("候选", r"候选"), ("材质", r"材质"), ("功能", r"功能"), ("颜色", r"颜色")],
    "失物寻人": [("方位", r"^方位"), ("能否寻回", r"能否寻回|寻回结论|找回"),
                 ("应期", r"^应期|寻回应期"), ("自失或被盗", r"自失|被盗|是否被盗"),
                 ("快慢", r"^快慢")],
    "测字": [("所测字", r"^所测之字|^所测字|^测字$|^字$|^字形"), ("拆字", r"拆出之字|拆字结果|字形拆解"),
              ("取格", r"取格|字格"), ("五行", r"五行")],
    "相术": [("三停", r"三停"), ("形局", r"形局|五行形"), ("神气", r"^神$|神气|神色"),
             ("气色", r"气色")],
    "天文占": [("太阳", r"^太阳$"), ("太阴", r"^太阴$"), ("应期", r"应期|时间窗"),
               ("相位", r"^相位|格局|六合")],
    "其他": [("本卦", r"本卦"), ("主辞", r"主辞|林辞"), ("用神", r"用神"),
             ("之卦", r"之卦|变卦")],
}


def _essence_value(value):
    t = re.sub(r"\s+", " ", _block_plain(value)).strip(" ：:，,")
    # 盘眼是给读者看的结论入口，不带底稿字段号、脚本口径或典籍行号。
    t = re.sub(r"[（(][^）)]*F\d{2}[^）)]*[）)]", "", t)
    t = re.sub(r"(?:依|见|按)\s*F\d{2}\s*[–—-]\s*(?:依\s*)?F\d{2}", "", t)
    t = re.sub(r"(?:依|见|按)\s*F\d{2}(?:\s*[/、／]\s*F\d{2})*", "", t)
    t = re.sub(r"(?<![A-Za-z])F\d{2}(?:\s*[/、／–—-]\s*F?\d{2})*", "", t)
    t = re.sub(r"《([^》]+)》\s*[:：]?\s*\d+(?:\s*[-–—]\s*\d+)?", r"《\1》", t)
    t = re.sub(r"脚本(?:原始输出|原始|判|输出|口径)?", "盘面", t)
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"[、，；,;]{2,}", "、", t)
    t = re.sub(r"[（(][\s、，；,;]*[）)]", "", t).strip(" ：:，,、；")
    t = re.split(r"[。；]", t, maxsplit=1)[0].strip()
    if len(t) > 46:
        cut = max(t.rfind(x, 0, 44) for x in "，、/")
        t = (t[:cut] if cut >= 18 else t[:44]).rstrip("，、/") + "…"
    return t


def _pan_essence(shufa, sections):
    specs = _ESSENCE_SPECS.get(shufa) or []
    if not specs:
        return []
    candidates = []

    def add(label, value, priority):
        label = _block_plain(label).strip(" ①-⑳①②③④⑤⑥⑦⑧⑨⑩")
        value = _essence_value(value)
        if (not label or not value or len(label) > 28
                or value in ("—", "-", "/", "无", "未给", "未判", "见下")):
            return
        candidates.append((label, value, priority))

    for sec in sections or []:
        role = sec.get("role")
        priority = 0 if role == "facts" else 2 if role == "summary" else 4
        topic = ""
        for b in sec.get("blocks") or []:
            typ = b.get("type")
            if typ == "subheading":
                topic = re.sub(r"^[\d.、\s]+", "", _block_plain(b.get("text")))
                continue
            if typ == "matrix":
                rows = b.get("rows") or []
                if not rows:
                    continue
                head = [_block_plain(x) for x in rows[0]] if b.get("header") else []
                body = rows[1:] if b.get("header") else rows
                if shufa == "相术" and head and head[0] == "停":
                    stops = []
                    for row in body:
                        if len(row) >= 2:
                            plain = _block_plain(row[-1])
                            if "未提供" in plain:
                                value = "未给"
                            else:
                                value = re.split(r"[＝=]", plain, maxsplit=1)[-1]
                                value = re.split(r"[，。《]", value, maxsplit=1)[0]
                            stops.append(f"{_block_plain(row[0])}{value}")
                    add("三停", " · ".join(stops), priority)
                # 投影后的盘面影响总表（项目/盘面事实/影响/说明）是写作者索引，不进盘眼取值
                if head and head[0] in ("项目", "编号") and any(
                        k in "".join(head) for k in ("盘面事实", "影响", "盘面值")):
                    continue
                # 金口诀四位全量表：合成 读者版盘眼值（如「乙（木·阴）」）
                if shufa == "金口诀" and head and "内容" in head:
                    for row in body:
                        if not row:
                            continue
                        fmap = {head[i]: row[i] for i in range(min(len(head), len(row)))}
                        content = _block_plain(fmap.get("内容", row[1] if len(row) > 1 else ""))
                        content = re.sub(r"[（(]([^）)]+)[）)]", r"\1", content)
                        wx = _block_plain(fmap.get("五行", ""))
                        yy = _block_plain(fmap.get("阴阳", ""))
                        jx = _block_plain(fmap.get("吉凶", ""))
                        extra = "·".join(x for x in (wx, yy, jx if jx not in ("—", "-", "") else "") if x)
                        if content and extra:
                            add(_block_plain(row[0]), f"{content}（{extra}）", priority)
                for row in body:
                    if len(row) >= 2:
                        add(row[0], row[1], priority)
                    for i, value in enumerate(row):
                        if i < len(head):
                            add(head[i], value, priority + 1)
            elif typ == "rows":
                for row in b.get("rows") or []:
                    if len(row) >= 2:
                        add(row[0], row[1], priority)
            elif typ in ("meta_grid", "summary_cards"):
                for item in b.get("items") or []:
                    add(item.get("label"), item.get("value"), priority)
            elif typ in ("paragraph", "summary_lead", "list"):
                texts = b.get("items") or [] if typ == "list" else [b.get("text") or ""]
                for text in texts:
                    plain = _block_plain(text)
                    for m in re.finditer(
                            r"(?:^|[。；\n])\s*([\w\u4e00-\u9fa5·（）()]{1,18})[：:]\s*"
                            r"([^。；\n]{1,180})", plain):
                        label = m.group(1)
                        add(label, m.group(2), priority + 2)
                        if topic and label in ("结论", "定性", "总断", "白话", "问事解读"):
                            add(topic, m.group(2), priority + 1)

    preferred = {
        "世应": ("世应", "世爻"), "大限": ("当前大限", "大限", "大限宫"),
        "大运": ("当前大运", "现阶段大运", "大运"), "宅型": ("宅型", "宅命"),
        "游年": ("游年九星", "游年"), "命主": ("命宫主星", "命主星", "命主"),
        "庙陷": ("七政庙旺", "庙旺", "庙陷"),
        "所测字": ("所测之字", "所测字", "字"), "拆字": ("拆出之字", "拆字结果", "拆字"),
    }
    numeric_ok = {"总分", "主算", "客算", "定算", "太乙落宫"}
    result = []
    for display, pattern in specs:
        if display == "四课":
            lessons = []
            for name in ("一课", "二课", "三课", "四课"):
                hits = [c for c in candidates if c[0].startswith(name) and "/" in c[1]]
                if hits:
                    value = max((c[1] for c in hits), key=len)
                    lessons.append(f"{name[0]} {value}")
            if len(lessons) == 4:
                result.append({"label": display, "value": "；".join(lessons)})
                continue
        if display == "四化":
            four = []
            for key in ("化禄", "化权", "化科", "化忌"):
                hit = next((c for c in candidates if c[0] == key), None)
                if hit:
                    four.append(f"{key[1]}{hit[1]}")
            if four:
                result.append({"label": display, "value": " · ".join(four)})
            continue
        hits = [c for c in candidates if re.search(pattern, c[0])]
        if display == "落宫" and shufa == "小六壬":
            _fh = [c for c in hits if "最终落宫" in c[0]]
            if _fh:
                hits = _fh
        if display in ("男方", "女方"):
            full = [c for c in hits if len(re.findall(
                r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]", c[1])) >= 4]
            if full:
                hits = full
        if display == "庙陷":
            hits = [c for c in hits if re.search(r"庙|陷", c[1])]
        elif display == "命主":
            hits = [c for c in hits if not re.search(r"同宫|相位|°|六合|拱|刑", c[1])]
        if display not in numeric_ok:
            hits = [c for c in hits if not re.fullmatch(r"[\d\s./%＋+\-−—]+", c[1])]
        if not hits:
            continue
        prefs = preferred.get(display, ())

        def rank(c):
            label = c[0]
            exact = 0 if re.fullmatch(pattern, label) else 1 if re.match(pattern, label) else 2
            pref = prefs.index(label) if label in prefs else len(prefs)
            return (pref, exact, c[2], len(label), -len(c[1]))

        label, value, _ = min(hits, key=rank)
        result.append({"label": display, "value": value})
    return result[:5] if len(result) >= 2 else []


def payload_from_text(shufa, text, question="", moment="", title=None):
    """厚解读底稿 → duan-v1 payload。

    报告只从底稿生成，不再解析脚本终端输出；facts/claims 等骨架字段一律由底稿各段
    派生，正文以 `source_sections` 为准。
    """
    if not _is_markdown_draft(text):
        raise ValueError(
            f"{shufa}：报告只能由厚解读底稿（Markdown）生成。请先按 docs/{shufa}.md 的段骨架"
            "写好底稿，再用 `cast.py <术法> --report-from <底稿.md> --out <前缀>` 出报告。")

    raw = (text or "").replace("\r\n", "\n")
    parsed_sections = source_sections(raw, shufa)
    if not parsed_sections:
        raise ValueError(f"{shufa}：底稿未解析出任何 `##` 大段，请检查标题格式（如「## ① 排盘（盘面事实）」）。")
    try:
        from util import report_ir
        content_ir = report_ir.compile_content_ir(shufa, raw, parsed_sections)
    except Exception:
        content_ir = {}

    def _plain(t):
        return re.sub(r"</?(?:b|i|code|a|strong|em)\b[^>]*>", "", t or "").strip()

    def _paras(sec):
        return [_plain(b.get("text")) for b in (sec.get("blocks") or [])
                if b.get("type") in ("paragraph", "summary_lead") and b.get("text")]

    def _top_verdict(t):
        """首个 `##` 之前的卷首语常写「一句话定性」，封面结论优先取它（正文不重复）。"""
        head = re.split(r"(?m)^##\s", t, maxsplit=1)[0]
        for para in re.split(r"\n\s*\n", head):
            p = re.sub(r"(?m)^>\s?", "", para.strip()).strip()
            if re.match(r"^\**一句话(定性|结论|总断)", p) and len(p) > 20:
                return _plain(_md_inline(p))
        return ""

    # 封面元信息：一级标题 + 开头引用行里的占时/问事
    doc_title = ""
    for ln in raw.split("\n"):
        m = _MD_HEAD_RE.match(ln.strip())
        if m and len(m.group(1)) == 1:
            doc_title = m.group(2).strip()
            break
    anchor = " ".join(ln.strip().lstrip("> ") for ln in raw.split("\n")
                      if ln.strip().startswith(">"))[:600]
    dm = re.search(r"\d{4}-\d{2}-\d{2}[ T]\d{1,2}:\d{2}", anchor)
    # 问事只取「问事／事项／所问：」那一行，剥掉 Markdown 记号与行内分隔，别把下一行「口径」串进来
    qm = re.search(r"(?m)^>\s*(?:问事|事项|所问|问)[（(]?[^：:\n]{0,12}[）)]?[：:]\s*(.+)$", raw)
    question_text = ""
    if qm:
        question_text = re.sub(r"\*+", "", qm.group(1))
        question_text = re.split(r"[｜|]", question_text)[0].strip()[:60]
    if not question_text:
        q2 = re.search(r"(?m)^>.*?事项[：:]\s*\**([^｜|\n]{2,60})", raw)
        if q2:
            question_text = re.sub(r"\*+", "", q2.group(1)).strip()

    # 盘面事实：仅取「盘面事实」段的键值表与表格前两列
    facts = []
    facts_sec = next((s for s in parsed_sections if s.get("role") == "facts"), None)
    for b in (facts_sec or {}).get("blocks") or []:
        if b.get("type") == "rows":
            facts.extend({"name": _plain(r[0]), "value": _plain(r[1])}
                         for r in b.get("rows") or [] if len(r) >= 2)
        elif b.get("type") == "matrix":
            rows = b.get("rows") or []
            for r in (rows[1:] if b.get("header") else rows):
                if len(r) >= 2:
                    facts.append({"name": _plain(r[0]), "value": _plain(r[1])})
    facts = facts[:18]

    summary_sec = next((s for s in parsed_sections if s.get("role") == "summary"), None)
    summary_bits = _paras(summary_sec or parsed_sections[0])
    # 封面「结论」：有定性段就用定性段首句；没有就去正文里找带结论口吻的一句，
    # 实在找不到才退回首段，绝不留一句「盘面见下」的空话。
    conclusion = _top_verdict(raw)
    if not conclusion:
        conclusion = summary_bits[0] if (summary_sec and summary_bits) else ""
    if not conclusion:
        for sec in parsed_sections:
            for p in _paras(sec):
                if re.match(r"^一句话(定性|结论|总断)", p):
                    conclusion = p
                    break
            if conclusion:
                break
    if not conclusion:
        for sec in parsed_sections:
            for p in _paras(sec):
                if 12 <= len(p) <= 220 and re.search(r"结论|定性|总断|评级|综上", p) \
                        and not re.match(r"^(套到|落到|依据|术语|反例|读法|符号|校验"
                                         r"|本节|本章|本文|本报告)", p):
                    conclusion = p
                    break
            if conclusion:
                break
    if not conclusion:
        conclusion = summary_bits[0] if summary_bits else ""
    claims = [{"text": p, "evidence": [{"type": "rule", "ref": f"{shufa}.断法"}],
               "confidence": "中"}
              for p in summary_bits[:6] if len(p) >= 8]
    if not claims:
        claims = [{"text": summary_bits[0] if summary_bits else (doc_title or f"{shufa}本次解读"),
                   "evidence": [{"type": "rule", "ref": f"{shufa}.断法"}],
                   "confidence": "中"}]

    hl = summary_bits[:3] or [f"{facts[0]['name']}：{facts[0]['value']}" if facts
                              else (doc_title or f"{shufa}本次解读")]
    term_items = find_terms(raw, facts, shufa)
    term_summary = "；".join(f"{x['词']}：{x['义']}" for x in term_items[:2]) \
        or "本盘术语与取值见「术语小抄」。"
    question_summary = "；".join(summary_bits[:2]) or "；".join(hl[:2]) \
        or f"本次{shufa}的判断见各专题章节。"
    essence = _pan_essence(shufa, parsed_sections)

    # 结构化互参事实（cross-facts-v1）：写进报告 meta，多术互参优先读它，HTML 文本抽取只作兜底
    try:
        from util import cross_facts as _xf
        cross_facts_data = _xf.build_facts(
            shufa, raw, question=(question or question_text),
            moment=(moment or (dm.group(0) if dm else "")), essence=essence, source="md")
    except Exception:
        cross_facts_data = {}

    def set_essence(label, value):
        value = _essence_value(value)
        if not value:
            return
        for item in essence:
            if item["label"] == label:
                item["value"] = value
                return
        essence.append({"label": label, "value": value})

    if shufa == "八字":
        change = re.search(r"([甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥]{2})运末[、，\s]+"
                           r"([甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥]{2})运初", raw[:1200])
        if change:
            set_essence("大运", f"{change.group(1)}运末 → {change.group(2)}运初")
        patterns = re.findall(r"(?m)^\|\s*特殊格局\s*\|\s*([^|\n]+)", raw)
        patterns = list(dict.fromkeys(_essence_value(x) for x in patterns if _essence_value(x)))
        if patterns:
            set_essence("格局", " · ".join(patterns[:3]))
    elif shufa == "金口诀":
        m = re.search(r"用爻\s*[＝=]\s*\*{0,2}([^*\n，。；]+)", raw)
        if m:
            set_essence("用爻", m.group(1))
    elif shufa == "风水":
        zhai = re.search(r"(?m)^\|\s*宅型\s*\|\s*([^|\n]*宅[^|\n]*)", raw)
        if zhai:
            set_essence("宅型", zhai.group(1))
        you = re.findall(r"(?m)^\|\s*F\d+\s*\|\s*游年九星\s*\|\s*([^|\n]+)", raw)
        if you:
            set_essence("游年", max(you, key=len))
        fly_vals = []
        for ln in raw.splitlines():
            if not (ln.startswith("| F") and "流年飞星" in ln):
                continue
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            val = cells[2] if len(cells) > 2 else ""
            if val:
                fly_vals.append(val)
        if fly_vals:
            val = max(fly_vals, key=lambda v: (len(re.findall(r"五黄|二黑|八白|九紫|一白", v)), len(v)))
            stars = re.findall(r"(?:五黄|二黑|八白|九紫)[^、，\s|]*", val)
            if stars:
                set_essence("飞星", " · ".join(stars))
            elif val:
                set_essence("飞星", val)

    return {
        "schema": "duan-v1",
        "method": title or doc_title or f"{shufa}（厚解读）",
        "meta": {
            "方法": shufa,
            "占期": moment or (dm.group(0) if dm else "") or
                    _dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "问事": question or question_text,
            "综合结论": conclusion or f"{shufa}盘面见下",
            "盘眼": essence,
        },
        "highlights": hl[:3],
        "terms": term_items,
        "segments": [],
        "source_sections": parsed_sections,
        "content_ir": content_ir,
        "facts": facts,
        "claims": claims,
        "timing": {
            "text": f"{shufa}本术未给应期刻度：到点只看断语里的信号是否兑现。",
            "note": "应期是观察刻度、不是承诺日期；到点只核对信号，不据此替换专业判断。",
        },
        "actions": {"qu": "按上文断语里「顺」的那一侧安排节奏",
                    "bi": "按上文断语里「滞/克」的那一侧留出退路",
                    "step": "今天做一件小事：把这份报告里你最在意的一条断语记下来，到观察点只核对它有没有兑现。"},
        "baihua": {"shuyu": term_summary, "wenshi": question_summary},
        "limitation": LIMITATION,
        "disclaimer": DISCLAIMER,
        "cross_facts": cross_facts_data,
    }


def emit(shufa, text, out_prefix, question="", moment="", title=None, gate=False):
    """厚解读底稿 → duan-v1 payload → 文档模型 → md/html。返回 (md 路径, html 路径)。"""
    from util import report
    payload = payload_from_text(shufa, text, question=question, moment=moment, title=title)
    doc = report.build(payload)
    cb = (lambda md_t, html_t: _gate_structure(shufa, md_t, html_t)) if gate else None
    return report.write(doc, out_prefix, gate=cb)


def manifest_doc(shufa, text, out_md, question="", moment="", title=None):
    """术法输出 → 盘面骨架（盘图 + 八列总表 + 附录五件）落 md，返回路径。

    与 `emit()` 分工：`emit()` 出「给人读的报告」；本函数出「给写作者写、给校验器查的
    底账骨架」——字段/盘面值/编号/盘图已全给，通道与程度留白待判。
    """
    from util import pan_manifest
    return pan_manifest.write(shufa, text, out_md, question=question,
                              moment=moment, title=title)
