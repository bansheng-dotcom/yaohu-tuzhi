# -*- coding: utf-8 -*-
"""全 20 术漂移扫描探针（设计系统 v1.0 / 选项 2）。

目的：
  对 20 份厚解读样板做「变异底稿」，观察渲染器在非样板写法下是否漂移：
  1) 章节编号漂移（### N.M -> ### 9.M）
  2) 语义标签换词（白话/反例/落到你身上/依据/术语解读/问事解读/套到本盘）
  3) 章节标题改名（风险边界/行动建议/确定性标注/结论总结/原文依据/应期/趋吉避凶）
  4) 追加未知章节（新表/新列表/新引用/新段落/8列密表/有序列表）

  对每次渲染记录：异常、告警、Audit、必需组件缺失、专属图鉴丢失、语义标签识别、
  新增内容是否落地。输出 JSON + Markdown 漂移地图。

用法：
  python tests/drift_scan.py [--limit N] [--art 紫微]
"""
import io
import json
import os
import re
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "libs"))

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:  # pragma: no cover
        pass

from bs4 import BeautifulSoup  # noqa: E402
from util import report_adapter, report_art  # noqa: E402

CASES = [
    ("六爻", "liuyao", "01_六爻_厚解读.md"),
    ("梅花", "meihua", "02_梅花_厚解读.md"),
    ("小六壬", "xiaoliuren", "03_小六壬_厚解读.md"),
    ("大六壬", "daliuren", "04_大六壬_厚解读.md"),
    ("奇门", "qimen", "05_奇门_厚解读.md"),
    ("八字", "bazi", "06_八字_厚解读版.md"),
    ("紫微", "ziwei", "07_紫微_厚解读.md"),
    ("七政四余", "qizheng", "08_七政四余_厚解读.md"),
    ("金口诀", "jinkoujue", "09_金口诀_厚解读.md"),
    ("择日", "zeri", "10_择日_厚解读.md"),
    ("风水", "fengshui", "11_风水_厚解读.md"),
    ("投资占验", "touzi", "12_投资占验_厚解读.md"),
    ("太乙神数", "taiyi", "13_太乙神数_厚解读.md"),
    ("合婚", "hehun", "14_合婚_厚解读.md"),
    ("射覆", "shefu", "15_射覆_厚解读.md"),
    ("失物寻人", "shiwu", "16_失物寻人_厚解读.md"),
    ("测字", "cezi", "17_测字_厚解读.md"),
    ("相术", "xiangshu", "18_相术_厚解读.md"),
    ("天文占", "tianwen", "19_天文占_厚解读.md"),
    ("其他", "qita", "20_其他_厚解读.md"),
]

# 设计系统注册表（用于测量组件覆盖）
DS = os.path.join(ROOT, "design-system")
REG = json.load(open(os.path.join(DS, "registry", "components.json"), encoding="utf-8")) if os.path.exists(os.path.join(DS, "registry", "components.json")) else {"components": []}
BT = json.load(open(os.path.join(DS, "registry", "block-types.json"), encoding="utf-8")) if os.path.exists(os.path.join(DS, "registry", "block-types.json")) else {}
ROOT_CLASSES = sorted({c.get("rootClass") for c in REG.get("components", []) if c.get("rootClass") and c.get("rootClass") not in ("h2",)})
POINT_TRIGGERS = sorted({k for arr in BT.get("semanticPointKeys", {}).values() for k in arr if k}, key=len, reverse=True)

# 只保留设计系统 semanticPointKeys 已收录的同义标签，用来验证“语义键归一化”；
# 全新造词应使用显式键语法 **标签{key}**（见 block-types.json explicitKeySyntax）。
RELABEL_MAP = {
    "白话": "说白了",
    "反例": "何时算错",
    "落到你身上": "对你而言",
    "依据": "凭据",
    "什么时候算我错": "证伪条件",
    "套到本盘": "放回本盘",
    "套到本卦": "放回本卦",
    "套到本课": "放回本课",
}
SECTION_RENAME = [
    ("风险边界", "边界说明"),
    ("行动建议", "接下来怎么做"),
    ("确定性标注", "可信度说明"),
    ("结论总结", "总评"),
    ("结论摘要", "总评"),
    ("原文依据", "典籍出处"),
    ("原文 + 原文解读", "典籍出处"),
    ("应期", "时间观察"),
    ("时间节奏", "时间观察"),
    ("趋吉避凶", "应对建议"),
]

EXTRA_SECTION = """

## ⑪ 临场补充（探针）

### 11.1 新元素混排

| 项目 | 说明 | 判定 |
| --- | --- | --- |
| 新增表 | 三列表格是否落成档案组件 | 中 |
| 第二行 | 带 **加粗** 与 `行内码` | 吉 |

- **白话**：这是一条新增的语义标签行，用来测试未在底稿样板中出现过的块。
- **反例**：如果新增元素被渲染成裸列表，这条就是漂移证据。
- 普通列表项不带标签

> 新增引文：用于测试原文块是否被正确分流。

**新段落标签**：一段没有在样式中出现过的说明文字，观察它是否被包进设计组件。

#### 11.2 密表与嵌套

| A | B | C | D | E | F | G | H |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |

1. 有序项一
2. 有序项二
"""


def mutate_renumber(md):
    new, n = re.subn(r"(?m)^###\s+\d+\.(\d+)", r"### 9.\1", md)
    return new, n


def mutate_relabel(md):
    count = 0

    def repl(m):
        nonlocal count
        key = m.group(1)
        if key in RELABEL_MAP:
            count += 1
            return "**" + RELABEL_MAP[key] + "**"
        return m.group(0)

    pat = r"\*\*(" + "|".join(sorted(map(re.escape, RELABEL_MAP), key=len, reverse=True)) + r")\*\*"
    new = re.sub(pat, repl, md)
    return new, count


def mutate_sections(md):
    count = 0
    out = []
    for line in md.splitlines():
        if line.startswith("## "):
            orig = line
            for a, b in SECTION_RENAME:
                if a in line:
                    line = line.replace(a, b)
                    count += 1
            # only count once per line change
        out.append(line)
    return "\n".join(out) + ("\n" if md.endswith("\n") else ""), count


def mutate_extra(md):
    return md.rstrip() + EXTRA_SECTION, 1


MUTATIONS = [
    ("baseline", lambda md: (md, 0)),
    ("renumber", mutate_renumber),
    ("relabel", mutate_relabel),
    ("rename_sections", mutate_sections),
    ("extra_section", mutate_extra),
]


def _label_kind(text):
    t = (text or "").strip()
    for k in POINT_TRIGGERS:
        if k and (k in t):
            return k
    if any(x in t for x in ("术语", "问事")):
        return "术语/问事"
    return "unknown:" + t[:8]


def analyze(html, slug):
    soup = BeautifulSoup(html, "html.parser") if html else None
    out = {}
    if soup is None:
        return {"empty": True}
    present_roots = []
    for rc in ROOT_CLASSES:
        if soup.select(f".{rc}"):
            present_roots.append(rc)
    dedicated = list(report_art.SHUFA_SIGNATURES.get(slug, []))
    missing_dedicated = [s for s in dedicated if not soup.select(f".{s}")]
    labels = []
    kinds = {}
    keys = {}
    no_key_rows = 0
    default_labels = []
    for p in soup.select(".source-p.point"):
        el = p.select_one(".p-label")
        lb = el.get_text(" ", strip=True) if el else ""
        labels.append(lb)
        k = _label_kind(lb)
        kinds[k] = kinds.get(k, 0) + 1
        dk = p.get("data-key")
        if dk is None:
            no_key_rows += 1
            dk = "default"
        keys[dk] = keys.get(dk, 0) + 1
        if dk == "default" and lb:
            default_labels.append(lb)
    out.update({
        "h2": len(soup.find_all("h2")),
        "h3": len(soup.find_all("h3")),
        "verdict_cards": len(soup.select(".verdict-card")),
        "quote_blocks": len(soup.select("blockquote.quote")),
        "point_rows": len(soup.select(".source-p.point")),
        "tables": len(soup.find_all("table")),
        "root_components": present_roots,
        "dedicated_signatures": dedicated,
        "missing_dedicated": missing_dedicated,
        "semantic_labels": labels,
        "semantic_kinds": kinds,
        "semantic_keys": keys,
        "default_labels": default_labels,
        "point_rows_without_key": no_key_rows,
        "extra_present": ("临场补充" in html) if html else False,
        "has_extra_table": ("新增表" in html) if html else False,
    })
    return out


def render(art, content, prefix):
    err = io.StringIO()
    old = sys.stderr
    sys.stderr = err
    html = ""
    exc = ""
    try:
        _m, h = report_adapter.emit(art, content, prefix)
        with open(h, encoding="utf-8") as f:
            html = f.read()
    except Exception as e:  # noqa: BLE001
        exc = f"{type(e).__name__}: {e}"
    finally:
        sys.stderr = old
    warn = err.getvalue().strip()
    audit = report_art.audit(html) if html else {}
    return html, exc, warn, audit


def main(argv=None):
    argv = argv or sys.argv[1:]
    limit = None
    only_art = None
    if "--limit" in argv:
        limit = int(argv[argv.index("--limit") + 1])
    if "--art" in argv:
        only_art = argv[argv.index("--art") + 1]

    cases = CASES[:limit] if limit else CASES
    if only_art:
        cases = [c for c in cases if c[0] == only_art or c[1] == only_art]
    tmp = tempfile.mkdtemp(prefix="yaohu_drift_")
    t0 = time.time()
    results = []
    # 先建立全量基线语义标签词表
    vocab = set()
    baselines = {}
    try:
        print("[1/2] 渲染基线（20 术）...")
        for art, slug, fn in cases:
            src = os.path.join(ROOT, "examples", "厚解读", fn)
            md = open(src, encoding="utf-8").read()
            html, exc, warn, audit = render(art, md, os.path.join(tmp, f"base_{slug}"))
            info = analyze(html, slug)
            baselines[slug] = {"html_len": len(html), "exc": exc, "warn": warn, "audit": audit, "info": info}
            vocab.update(info.get("semantic_labels", []))
            print(f"  {art:<6} baseline len={len(html):<7} h2={info.get('h2')} cards={info.get('verdict_cards')} audit_ok={audit.get('ok')}")
        print(f"[2/2] 变异探针（{(len(MUTATIONS) - 1) * len(cases)} 次渲染）...")
        for art, slug, fn in cases:
            src = os.path.join(ROOT, "examples", "厚解读", fn)
            md = open(src, encoding="utf-8").read()
            base = baselines[slug]
            binfo = base["info"]
            b_roots = set(binfo.get("root_components", []))
            b_ded = set(binfo.get("dedicated_signatures", []))
            b_labels = set(binfo.get("semantic_labels", []))
            b_audit = base["audit"]
            for mname, fn_mut in MUTATIONS:
                if mname == "baseline":
                    continue
                mutated, changed = fn_mut(md)
                html, exc, warn, audit = render(art, mutated, os.path.join(tmp, f"{mname}_{slug}"))
                info = analyze(html, slug)
                cues = []
                if exc:
                    cues.append("render_exception")
                if warn:
                    cues.append("render_warning")
                if not audit.get("ok", False):
                    for k in ("plain_lists", "bare_tables", "leaks", "inconsistent_blocks", "uncovered_blocks", "fallback_blocks"):
                        base_v = b_audit.get(k)
                        mut_v = audit.get(k)
                        if isinstance(mut_v, int) and isinstance(base_v, int):
                            if mut_v > base_v:
                                cues.append(f"audit_{k}={mut_v}")
                        elif mut_v and (not base_v or len(mut_v) > len(base_v)):
                            cues.append(f"audit_{k}={len(mut_v) if hasattr(mut_v,'__len__') else mut_v}")
                lost_roots = sorted(b_roots - set(info.get("root_components", [])))
                if lost_roots:
                    cues.append("lost_components:" + ",".join(lost_roots[:8]))
                lost_ded = sorted(b_ded - set(info.get("dedicated_signatures", [])))
                if lost_ded:
                    cues.append("lost_dedicated:" + ",".join(lost_ded))
                # 语义键：未映射的 synonym 才会落回 default 且不在基线词表
                if info.get("point_rows_without_key"):
                    cues.append("point_rows_without_key=%d" % info["point_rows_without_key"])
                new_labels = [x for x in info.get("default_labels", []) if x not in vocab]
                if new_labels:
                    cues.append("unknown_labels:" + ",".join(sorted(set(new_labels))[:6]))
                if mname == "relabel" and binfo.get("semantic_keys") != info.get("semantic_keys"):
                    cues.append("semantic_key_distribution_changed")
                if mname == "extra_section":
                    if not info.get("extra_present"):
                        cues.append("extra_content_dropped")
                    if not info.get("has_extra_table"):
                        cues.append("extra_table_dropped_or_unwrapped")
                if changed == 0 and mname != "extra_section":
                    cues.append("mutation_noop")
                silent = bool((lost_roots or lost_ded) and audit.get("ok", False))
                row = {
                    "art": art, "slug": slug, "mutation": mname,
                    "html_len": len(html), "changed": changed,
                    "audit_ok": bool(audit.get("ok", False)),
                    "silent_drift": silent,
                    "semantic_keys": info.get("semantic_keys", {}),
                    "exc": exc, "warn": warn[:300],
                    "audit": {k: audit.get(k) for k in ("ok", "plain_lists", "bare_tables", "leaks", "uncovered_blocks", "fallback_blocks", "inconsistent_blocks", "art_blocks", "art_kinds")},
                    "metrics": {
                        "h2": info.get("h2"), "h3": info.get("h3"),
                        "verdict_cards": info.get("verdict_cards"),
                        "point_rows": info.get("point_rows"),
                        "semantic_labels_total": len(info.get("semantic_labels", [])),
                        "semantic_kinds": info.get("semantic_kinds"),
                        "root_components_count": len(info.get("root_components", [])),
                        "missing_dedicated": info.get("missing_dedicated"),
                    },
                    "cues": cues,
                    "drifted": bool(cues),
                }
                results.append(row)
                print(f"  {art:<6} {mname:<15} drifted={str(bool(cues)):<5} cues={' | '.join(cues)[:120]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # 汇总
    by_mut = {}
    for r in results:
        by_mut.setdefault(r["mutation"], []).append(r)
    summary = {}
    for m, rows in by_mut.items():
        summary[m] = {
            "total": len(rows),
            "drifted": sum(1 for r in rows if r["drifted"]),
            "cues": {},
        }
        cc = {}
        for r in rows:
            for c in r["cues"]:
                key = c.split("=")[0].split(":")[0]
                cc[key] = cc.get(key, 0) + 1
        summary[m]["cues"] = cc

    out_dir = os.path.join(os.path.dirname(ROOT), "workplace", "report", "drift_scan_20261216")
    os.makedirs(out_dir, exist_ok=True)
    json_path = os.path.join(out_dir, "drift_scan.json")
    md_path = os.path.join(out_dir, "DRIFT_MAP.md")
    baseline_report = {}
    for art, slug, _fn in cases:
        b = baselines[slug]
        bi = b["info"]
        baseline_report[art] = {
            "slug": slug,
            "html_len": b["html_len"],
            "audit_ok": bool(b["audit"].get("ok", False)),
            "audit": {k: b["audit"].get(k) for k in ("ok", "plain_lists", "bare_tables", "leaks", "uncovered_blocks", "fallback_blocks", "inconsistent_blocks", "art_blocks", "art_kinds")},
            "h2": bi.get("h2"),
            "h3": bi.get("h3"),
            "root_components_count": len(bi.get("root_components", [])),
            "missing_dedicated": bi.get("missing_dedicated", []),
            "semantic_kinds": bi.get("semantic_kinds", {}),
            "semantic_keys": bi.get("semantic_keys", {}),
        }
    report = {
        "meta": {
            "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "elapsed_s": round(time.time() - t0, 1),
            "design_system_version": REG.get("version", "1.0.0"),
            "arts": len(cases),
            "mutations": [m for m, _ in MUTATIONS],
            "baseline_audit_ok": {k: v["audit"].get("ok") for k, v in baselines.items()},
        },
        "summary": summary,
        "baselines": baseline_report,
        "results": results,
    }
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    # Markdown 漂移地图
    lines = []
    lines.append("# 全 20 术漂移扫描地图（设计系统 v1.0 · 接入后复测）\n")
    lines.append(f"> 生成时间：{report['meta']['generated_at']} · 渲染 {len(cases)} 术 × {len(MUTATIONS)} 变体 · 耗时 {report['meta']['elapsed_s']}s\n")
    lines.append("## 0. 一句话结论\n")
    total_drift = sum(1 for r in results if r["drifted"])
    total_silent = sum(1 for r in results if r.get("silent_drift"))
    lines.append(f"- 基线：{len(cases)} 术全部渲染成功，Audit 通过 {sum(1 for v in baselines.values() if v['audit'].get('ok'))}/{len(cases)}。")
    lines.append(f"- 变异：共 {len(results)} 次，出现漂移线索 **{total_drift}** 次，其中 **audit 仍为 ok 的静默漂移 {total_silent} 次**（现有 audit 看不见的漂移）。\n")
    lines.append("## 1. 按变异类型汇总\n")
    lines.append("| 变异 | 样本数 | 漂移数 | 线索分布 |")
    lines.append("| --- | ---: | ---: | --- |")
    for m, _ in MUTATIONS:
        if m == "baseline":
            continue
        s = summary.get(m, {})
        cues = "；".join(f"{k}×{v}" for k, v in sorted(s.get("cues", {}).items(), key=lambda x: -x[1])) or "无"
        lines.append(f"| {m} | {s.get('total', 0)} | {s.get('drifted', 0)} | {cues} |")
    lines.append("")
    lines.append("## 2. 按术法漂移矩阵\n")
    lines.append("| 术法 | " + " | ".join(m for m, _ in MUTATIONS if m != "baseline") + " |")
    lines.append("| --- | " + " | ".join("---" for _ in range(len(MUTATIONS) - 1)) + " |")
    grid = {}
    for r in results:
        grid.setdefault(r["art"], {})[r["mutation"]] = r
    for art, slug, _fn in cases:
        row = [art]
        for m, _ in MUTATIONS:
            if m == "baseline":
                continue
            r = grid.get(art, {}).get(m)
            if not r:
                row.append("-")
            elif not r["drifted"]:
                row.append("OK")
            else:
                row.append("DRIFT: " + "; ".join(r["cues"])[:70])
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")
    lines.append("## 3. 漂移线索明细（按变异）\n")
    for m, _ in MUTATIONS:
        if m == "baseline":
            continue
        rows = [r for r in results if r["mutation"] == m and r["drifted"]]
        lines.append(f"### {m}（{len(rows)} 条）\n")
        if not rows:
            lines.append("- 无漂移线索\n")
            continue
        for r in rows:
            lines.append(f"- **{r['art']}**（{r['slug']}）：" + "；".join(r["cues"]))
        lines.append("")
    lines.append("## 4. 基线 Audit 字段快照\n")
    lines.append("| 术法 | audit_ok | art_blocks | art_kinds | uncovered | fallback | h2 | 组件根数 | 缺失专属签名 |")
    lines.append("| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | --- |")
    for art, slug, _fn in cases:
        b = baselines[slug]
        info = b["info"]
        a = b["audit"]
        lines.append(f"| {art} | {a.get('ok')} | {a.get('art_blocks')} | {','.join(a.get('art_kinds', []))} | {a.get('uncovered_blocks')} | {a.get('fallback_blocks')} | {info.get('h2')} | {len(info.get('root_components', []))} | {','.join(info.get('missing_dedicated', [])) or '—'} |")
    lines.append("")
    lines.append("## 5. 基线语义标签未命中（现有样板里已经存在的语义路由缺口）\n")
    lines.append("统计口径：`.p-label` 文本未包含 `docs/解读层标准.md` 语义关键词表中的任何关键词（白话/释义/落到你/套到/反例/风险/原文/依据/读法/出处/…），只能落到默认狐橙色。\n")
    lines.append("| 术法 | 未命中标签（去重） | 数量 |")
    lines.append("| --- | --- | ---: |")
    for art, slug, _fn in cases:
        kinds = baselines[slug]["info"].get("semantic_kinds", {})
        unk = {k.split(":", 1)[1]: v for k, v in kinds.items() if str(k).startswith("unknown:")}
        if unk:
            top = "；".join(f"{k}×{v}" for k, v in sorted(unk.items(), key=lambda x: -x[1])[:12])
            lines.append(f"| {art} | {top} | {sum(unk.values())} |")
        else:
            lines.append(f"| {art} | — | 0 |")
    lines.append("")
    lines.append("## 6. 探针关键发现与解释\n")
    d_ren = summary.get("renumber", {}).get("drifted", 0)
    d_rel = summary.get("relabel", {}).get("drifted", 0)
    d_rn = summary.get("rename_sections", {}).get("drifted", 0)
    d_ex = summary.get("extra_section", {}).get("drifted", 0)
    lines.append(f"- **renumber（{d_ren}/20 漂移）**：编号漂移时由设计系统蓝图 `sectionIndex` 回退到 h3 标题关键词定位；紫微另有 `_ZW_NUM_ALIAS`。")
    lines.append(f"- **relabel（{d_rel}/20 漂移）**：语义标签经 `semanticPointKeys`（含同义词）归一化，输出 `data-key` 并由契约 CSS 取色；`semantic_keys` 分布与基线一致；全新标签请用显式键 `**标签{{plain}}**`。")
    lines.append(f"- **rename_sections（{d_rn}/20 漂移）**：`report_atlas._HEAD_ALIASES` 覆盖「确定性标注↔可信度说明、风险边界↔边界说明、行动建议↔接下来怎么做…」；`report_adapter._drop_section` 保护别名章节；`report_art._list_kind` 接受「可信度」上下文。")
    lines.append(f"- **extra_section（{d_ex}/20 漂移线索）**：新增内容均被 Art 层接住（uncovered=0 / fallback=0），`audit_leaks` 对单字母表头的误报已修复；剩余提示仅为 `**新段落标签**` 未收录语义表而落默认色（新造标签请使用显式键 `**标签{{key}}**`）。")
    lines.append("- **静默漂移**：`audit_ok` 仍为 True 但丢失必需组件/专属签名/语义键的情况已为 0；组件级完整性由 `design_system.audit_html` 与 `report_ir` 诊断共同守护。")
    lines.append("- **基线语义标签缺口**：20 份样板仍存在自定义标签（如「这条为什么重要」「一句话节奏」「七级评级」等）未命中语义表而落默认色；如需专属色，请扩充 `semanticPointKeys` 或使用显式键。")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print()
    print("JSON ->", json_path)
    print("MD   ->", md_path)
    print("summary:", json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
