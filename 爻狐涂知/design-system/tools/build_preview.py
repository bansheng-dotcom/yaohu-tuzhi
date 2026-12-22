# -*- coding: utf-8 -*-
"""生成 design-system/preview/index.html（组件 Gallery + 蓝图总览）。"""
import html
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def J(rel):
    with open(os.path.join(BASE, rel), encoding="utf-8") as f:
        return json.load(f)

tokens = J("tokens/tokens.json")
reg = J("registry/components.json")
bt = J("registry/block-types.json")
shared = J("blueprints/_shared.json")
blueprints = []
bdir = os.path.join(BASE, "blueprints")
for fn in sorted(os.listdir(bdir)):
    if fn.endswith(".json") and not fn.startswith("_"):
        blueprints.append(J("blueprints/" + fn))

E = html.escape
core = tokens["color"]["core"]
semantic = tokens["color"]["semantic"]

swatches = [
    ("墨", core["ink"], "--ink", "标题、正文重点、墨线"),
    ("狐橙", core["fox"], "--fox", "章序方章、关键线、当前高亮"),
    ("青玉", core["jade"], "--jade", "吉、正向、装饰方点"),
    ("朱砂", core["cinnabar"], "--cinnabar", "凶、警示、裁决、印章"),
    ("纸白", core["paper"], "--paper", "纸页与卡片底"),
    ("深狐橙", core["fox-deep"], "--fox-deep", "标签文字、引号章"),
    ("深青玉", core["jade-deep"], "--jade-deep", "白话标签、正向判定"),
    ("狐橙浅底", core["fox-soft"], "--fox-soft", "导语底、强调条底"),
    ("细线", core["line2"], "--line2", "区块外框、栏间线"),
    ("次纸", core["paper-deep"], "--paper-deep", "表头、折叠区"),
]
sw_html = "".join(
    f'<div class="sw"><div class="c" style="background:{v}"></div><div class="m"><b>{n}</b><span>{E(tok)} · {v}</span><em>{E(desc)}</em></div></div>'
    for n, v, tok, desc in swatches
)

scale = {x["id"]: x for x in tokens["font"]["scale"]}
def meta(tid):
    x = scale[tid]
    return f'{x["role"]} · {x["family"]} {x["size"]} / {x["weight"]}'

type_rows = [
    ("cover-title", '<div class="tr-cover">命理典藏册</div>'),
    ("chapter-title", '<div class="tr-h2">盘面解读</div>'),
    ("section-title", '<div class="tr-h3"><span style="font-family:var(--num);font-size:8pt;color:var(--fox-deep);margin-right:2.4mm">1.3</span>四化与飞星</div>'),
    ("final-verdict", '<div class="tr-verdict">是「富而不隆、贵而不显」的命。</div>'),
    ("body", '<div class="tr-body">每一句判断都回指盘面事实；分歧用天平图并列甲乙并给出裁决，风险边界单独成章。</div>'),
    ("quote", '<div class="tr-quote">「一命宫、二兄弟、三妻妾、四子女、五财帛、六疾厄、七迁移、八奴仆、九官禄、十田宅、十一福德、十二父母」</div>'),
    ("label-chip", '<div><span class="tr-label">白话</span> <span class="tr-label" style="background:var(--cin-wash);color:var(--cinnabar)">反例</span> <span class="tr-label" style="background:var(--ink-wash);color:var(--ink2)">依据</span></div>'),
    ("section-no", '<div class="tr-num">01　02　03　2026　丙午</div>'),
]
type_html = "".join(
    f'<div class="tr-row"><div class="tr-meta"><b>{E(scale[tid]["role"])}</b><span>{E(scale[tid]["family"] + " · " + scale[tid]["size"] + " · " + str(scale[tid]["weight"]))}</span></div><div>{h}</div></div>'
    for tid, h in type_rows
)

def component_rows(family):
    rows = []
    for c in reg["components"]:
        if c.get("family") != family:
            continue
        rows.append(
            "<tr>"
            f"<td><code>{E(c['id'])}</code></td>"
            f"<td><b>{E(c['name'])}</b></td>"
            f"<td><code>{E(c.get('rootClass',''))}</code></td>"
            f"<td>{E(', '.join(c.get('requiredParts', [])))}</td>"
            f"<td>{E(' / '.join(c.get('variants', [])) or '—')}</td>"
            f"<td>{E(', '.join(c.get('usedBy', [])))}</td>"
            "</tr>"
        )
    return "".join(rows)

core_table = component_rows("core")
ziwei_table = component_rows("ziwei")
fallback_table = component_rows("art-fallback")

bt_rows = "".join(
    f"<tr><td><code>{E(b['id'])}</code></td><td><b>{E(b['name'])}</b></td><td>{E('、'.join(b.get('requiredFields', [])))}</td><td><code>{E(', '.join(b.get('mapsTo', [])))}</code></td></tr>"
    for b in bt["blockTypes"]
)

bp_rows = []
for bp in blueprints:
    badge_cls = "frozen" if bp["status"] == "frozen" else "draft"
    badge = "已冻结" if bp["status"] == "frozen" else "待迁移"
    docs = ", ".join(os.path.basename(x) for x in bp.get("docFiles", []))
    golds = ", ".join(os.path.basename(x) for x in bp.get("golds", []))
    bp_rows.append(
        "<tr>"
        f"<td><b>{E(bp['art'])}</b></td><td><code>{E(bp['slug'])}</code></td>"
        f"<td><span class='g-badge {badge_cls}'>{badge}</span></td>"
        f"<td>{E(docs)}</td>"
        f"<td>{len(bp.get('sourceSections', []))}</td>"
        f"<td>{len(bp.get('renderOutline', []))}</td>"
        f"<td>{len(bp.get('observedComponents', []))}</td>"
        f"<td>{E(golds)}</td>"
        "</tr>"
    )
bp_rows = "".join(bp_rows)

stage = {
    "chapter": """<div class="g-stage">
<p class="g-id">chapter-title · section-heading</p>
<div class="g-chapter"><span class="k">第 三 章</span><span class="t">盘面解读</span><span class="s">这个盘在说什么</span><span class="n">03</span></div>
<div style="height:3.4mm"></div>
<div class="g-sec"><span class="n">2.1</span><span class="t">命宫丙戌·紫微天相</span><span class="s">一个想当正经人的人</span></div>
</div>""",
    "verdict": """<div class="g-stage">
<p class="g-id">verdict-card · source-p.point</p>
<div class="g-vc">
  <div class="vh"><span class="vl">命宫</span><div class="cc">命宫坐紫微天相「得地」，是全盘最端正的一格——底色是"讲规矩、要体面"。</div></div>
  <div class="vb">
    <p><span class="g-pt jade">白话</span>你不是靠一股狠劲翻身的人；你靠的是"稳、正、有人信"。</p>
    <p><span class="g-pt ochre">落到你身上</span>最强的一格在官禄（廉贞庙），把力气用在"有明确职责边界"的事上。</p>
    <p><span class="g-pt cin">反例</span>若把"稳"读成"不动"，就会错过 45 岁以后官禄大限的正位。</p>
    <p><span class="g-pt ink">依据</span>命宫丙戌·紫微得·天相得；官禄戊寅·廉贞庙。</p>
  </div>
</div>
</div>""",
    "quote": """<div class="g-stage">
<p class="g-id">art-quote · art-note-line</p>
<blockquote class="g-quote">「一命宫、二兄弟、三妻妾、四子女、五财帛、六疾厄、七迁移、八奴仆、九官禄、十田宅、十一福德、十二父母」<cite>出处复核：《紫微斗数全书》「安十二宫」后所列宫序</cite></blockquote>
<div style="height:3mm"></div>
<div class="g-note">排盘另判「吉格 4 / 凶格 1 / 破格 1，结论：凶（吉中带破）」。<b>这个「凶」不是「命凶」</b>，而是格吉而化忌冲强宫的技术判语。</div>
</div>""",
    "def": """<div class="g-stage">
<p class="g-id">def-list · risk boundary (.bound)</p>
<div class="g-def">
  <div class="row"><span class="k">读法</span><span class="v">一宫一格，从「宫名 → 主星亮度 → 辅星 → 大限」读到宫干；十二宫<b>逆时针</b>排。</span></div>
  <div class="row bound"><span class="k">风险边界</span><span class="v">不构成医疗、法律、投资、婚姻等任何专业决策依据；重大事项请咨询相应专业人士。</span></div>
</div>
</div>""",
    "diverge": """<div class="g-stage">
<p class="g-id">art-diverge · 分歧天平</p>
<div class="g-diff">
  <div class="side"><em>甲 · 三合派</em><h5>命宫紫微天相得地</h5><p>以亮度表为准：得地为中档，主权贵、稳重、有威仪。</p></div>
  <div class="side cin"><em>乙 · 四化派</em><h5>不入庙旺，为孤神</h5><p>以古本原文为准：得地非庙旺，且辅弼不在命，孤君之象。</p></div>
  <div class="judge"><div class="seal"><i>判</i><b>两说并列</b></div><div><p style="margin:0;font-size:8.2pt;line-height:1.9;color:var(--ink2)">两说并不矛盾：<b style="color:var(--ink)">亮度表给"得地"，古本给"孤神"</b>。结论取"中档偏吉、须自请辅弼"。</p></div></div>
</div>
</div>""",
    "final": """<div class="g-stage">
<p class="g-id">final-verdict · 判词图版</p>
<div class="g-judge">
  <p class="ask"><b>你问的事</b>这一生的格局成色如何，35–44 岁这一步大限该往哪里使劲</p>
  <p class="main">是「富而不隆、贵而不显」的命，不是「一把翻身」的命。</p>
</div>
</div>""",
    "palaces": """<div class="g-stage">
<p class="g-id">zw-palaces · 十二宫图鉴（片段）</p>
<div class="g-pal">
  <div class="cell noble"><div class="head"><span class="br">戌</span><span class="name">命宫</span></div><div class="stars">紫微 · 天相</div><div class="aux">辅 · 铃星</div></div>
  <div class="cell"><div class="head"><span class="br">酉</span><span class="name">兄弟</span></div><div class="stars">天机 · 巨门</div><div class="aux">辅 · 擎羊</div></div>
  <div class="cell"><div class="head"><span class="br">午</span><span class="name">财帛</span></div><div class="stars">武曲 · 天府</div><div class="aux">辅 · 地劫</div></div>
  <div class="cell"><div class="head"><span class="br">寅</span><span class="name">官禄</span></div><div class="stars">廉贞庙</div><div class="aux">全盘最亮的一格</div></div>
</div>
</div>""",
    "impact": """<div class="g-stage">
<p class="g-id">zw-impact · 影响权重图谱（片段）</p>
<div class="g-impact">
  <div style="display:flex;justify-content:space-between;align-items:baseline;font-family:var(--serif);font-weight:700;font-size:9.4pt"><b>影响权重图谱</b><span style="font-size:7pt;color:var(--muted);font-weight:400">共 14 项 · 按决定力分层</span></div>
  <div class="bar"><i class="foxt" style="flex:9"></i><i class="jade" style="flex:5"></i></div>
  <div class="legend"><span class="foxt">决定级 <b>9</b></span><span class="jade">修正级 <b>5</b></span></div>
  <div class="cards">
    <div class="card"><header><span class="no">01</span><span class="tag">决定</span></header><h5>生日/性别</h5><span class="val">1990-05-15 14:00 男</span><p>全盘由此推出；时辰错则命宫、身宫、四柱全错</p></div>
    <div class="card"><header><span class="no">02</span><span class="tag">决定</span></header><h5>四柱</h5><span class="val">庚午 辛巳 庚辰 癸未</span><p>干支与十神结构，直接影响格局定级</p></div>
  </div>
</div>
</div>""",
    "timeline": """<div class="g-stage">
<p class="g-id">zw-future · 观察刻度尺（3/4/5 列均分铺满）</p>
<div class="g-timeline">
  <div class="col"><div class="year"><b>2027</b><span>丁未</span></div><span class="pal">田宅</span><p>流年命宫落子女：看「有没有一件带人/作品的事成了」</p></div>
  <div class="col"><div class="year"><b>2028</b><span>戊申</span></div><span class="pal">田宅</span><p>流年命宫落夫妻：看「关系有没有变动」</p></div>
  <div class="col"><div class="year"><b>2029</b><span>己酉</span></div><span class="pal">田宅</span><p>流年落兄弟（巨机擎羊）：看「有没有一次口舌摩擦」</p></div>
  <div class="col"><div class="year"><b>2030</b><span>庚戌</span></div><span class="pal">田宅</span><p>流年回首命宫：看「有没有一次『回到自己』的决定」</p></div>
  <div class="col"><div class="year"><b>2031</b><span>辛亥</span></div><span class="pal">田宅</span><p>流年落父母：看「文书、长辈、房子这条线」</p></div>
</div>
</div>""",
}

nav_items = [
    ("#s1", "01", "Tokens 令牌"),
    ("#s2", "02", "公共内核组件"),
    ("#s3", "03", "紫微专属组件"),
    ("#s4", "04", "Art 兜底层与内容块"),
    ("#s5", "05", "二十术蓝图"),
]
nav_html = "".join(f'<li><a href="{h}"><span>{n}</span><span>{E(t)}</span></a></li>' for h, n, t in nav_items)

doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta content="width=device-width,initial-scale=1" name="viewport"/>
<title>爻狐涂知 · 报告设计系统 v1.0</title>
<link rel="stylesheet" href="../tokens/tokens.css"/>
<link rel="stylesheet" href="gallery.css"/>
</head>
<body>
<main class="gx">
  <header>
    <div class="gx-mast"><b>爻狐涂知 · 报告设计系统</b><span>YAOHU TUZHI · REPORT DESIGN SYSTEM</span></div>
    <span class="gx-kicker">DESIGN SYSTEM · v1.0.0</span>
    <h1>报告设计系统</h1>
    <p class="gx-lead">从两份紫微金标（<code>07_紫微.html</code>、<code>07_紫薇02样例.html</code>）与 <code>docs/</code> 全部规范冻结而成：Tokens → 组件注册表 → 20 术蓝图 → 内容块契约。它是渲染器、设计师与内容生产者的唯一视觉真相源。</p>
    <div class="gx-rule"></div>
    <div class="gx-meta">
      <span><i>components</i>{len(reg.get('components', []))} 个组件</span>
      <span><i>blueprints</i>{len(blueprints)} 份</span>
      <span><i>block-types</i>{len(bt.get('blockTypes', []))} 个</span>
      <span><i>gold-classes</i>100% 覆盖</span>
      <span><i>frozen</i>2026-12-16</span>
    </div>
    <ol class="gx-nav">{nav_html}</ol>
  </header>

  <section id="s1">
    <h2><span class="t">Tokens 令牌</span></h2>
    <p>最终生效色板取自金标 <code>body[data-shufa]</code> 级联（纯白纸本 + 黑白狐橙青玉朱砂）。所有报告必须以 <code>&lt;body data-shufa="..."&gt;</code> 启用最终色板；新组件禁止硬编码色值。</p>
    <h3>核心色</h3>
    <div class="sw-grid">{sw_html}</div>
    <h3>字体系统</h3>
    <p><b>衬线</b>论断与仪式感 · <b>无衬线</b>阅读与界面 · <b>等宽</b>索引与刻度。以下为最终字号阶实样。</p>
    <div class="type-ramp">{type_html}</div>
  </section>

  <section id="s2">
    <h2><span class="t">公共内核组件</span></h2>
    <p>20 术共享的语义组件。所有组件遵循：纸白底、零圆角、无浮起、细线分栏、语义色只点睛。</p>
    {stage["chapter"]}
    {stage["verdict"]}
    {stage["quote"]}
    {stage["def"]}
    {stage["diverge"]}
    {stage["final"]}
    <h3>公共组件注册表</h3>
    <div style="overflow-x:auto">
    <table class="g-table">
      <thead><tr><th>ID</th><th>名称</th><th>rootClass</th><th>requiredParts</th><th>variants</th><th>usedBy</th></tr></thead>
      <tbody>{core_table}</tbody>
    </table>
    </div>
  </section>

  <section id="s3">
    <h2><span class="t">紫微专属组件</span></h2>
    <p>紫微专属信息图由两份金标冻结；<code>07_紫微.html</code> 与 <code>07_紫薇02样例.html</code> <b>两份均为最低标准（不是上限）</b>，完整骨架与紫微编辑层信息图都必须达到。<code>zw-</code> 命名空间中 <code>zw-impact / zw-scores / zw-six / zw-cross / zw-future</code> 已被跨术复用，按通用组件维护。</p>
    {stage["palaces"]}
    {stage["impact"]}
    {stage["timeline"]}
    <h3>紫微组件注册表</h3>
    <div style="overflow-x:auto">
    <table class="g-table">
      <thead><tr><th>ID</th><th>名称</th><th>rootClass</th><th>requiredParts</th><th>variants</th><th>usedBy</th></tr></thead>
      <tbody>{ziwei_table}</tbody>
    </table>
    </div>
    <p style="margin-top:3mm"><span class="g-badge forbid">紫微禁用</span> {E(" / ".join(reg.get("forbiddenForZiwei", [])))}</p>
    <h3>八字专属组件（frozen · 双金标）</h3>
    <p>八字已按双金标冻结蓝图；06_八字.html（乾造）与 06_八字02样例.html（坤造）两份均为最低标准，不是上限。</p>
    <div style="overflow-x:auto">
    <table class="g-table">
      <thead><tr><th>ID</th><th>名称</th><th>rootClass</th><th>requiredParts</th><th>variants</th><th>usedBy</th></tr></thead>
      <tbody>{component_rows("bazi")}</tbody>
    </table>
    </div>
  </section>

  <section id="s4">
    <h2><span class="t">Art 兜底层与内容块</span></h2>
    <p>未命中专属转换的章节必须落到 Art 层高档语义组件，禁止裸列表/裸表/降级外观。内容块契约来自 <code>docs/解读层标准.md</code>、<code>docs/厚解读结构统计.md</code>、<code>docs/RULE_SPEC_盘面覆盖.md</code>、<code>docs/_段落增补规范.md</code>。</p>
    <h3>Art 兜底组件</h3>
    <div style="overflow-x:auto">
    <table class="g-table">
      <thead><tr><th>ID</th><th>名称</th><th>rootClass</th><th>requiredParts</th><th>variants</th><th>usedBy</th></tr></thead>
      <tbody>{fallback_table}</tbody>
    </table>
    </div>
    <h3>内容块契约</h3>
    <div style="overflow-x:auto">
    <table class="g-table">
      <thead><tr><th>id</th><th>名称</th><th>requiredFields</th><th>mapsTo</th></tr></thead>
      <tbody>{bt_rows}</tbody>
    </table>
    </div>
  </section>

  <section id="s5">
    <h2><span class="t">二十术蓝图</span></h2>
    <p>每份蓝图包含：分术文档输出格式（<code>docOutputFormats</code>）、底稿章节（<code>sourceSections</code>）、当前渲染章节与组件（<code>renderOutline</code>）、专属签名（<code>dedicatedSignatures</code>）、必需/禁止组件。紫微已冻结，其余 19 术标记为待迁移。</p>
    <div style="overflow-x:auto">
    <table class="g-table">
      <thead><tr><th>术法</th><th>slug</th><th>状态</th><th>规范文档</th><th>底稿段</th><th>渲染章</th><th>组件</th><th>金标/样例</th></tr></thead>
      <tbody>{bp_rows}</tbody>
    </table>
    </div>
    <h3>共享硬契约（_shared.json）</h3>
    <ul style="margin:1mm 0 3mm;padding-left:5mm;font-size:8.2pt;line-height:1.9;color:var(--ink2)">
      <li>三层结构：L1 事实层 → L2 解读层 → L3 落地层</li>
      <li>原文五步链：原文 → 逐句白话 → 套到本盘/本卦/本课 → 落到你身上 → 什么时候算我错</li>
      <li>白话三段式：术语解读 → 白话长段（≥80 字、第二人称）→ 行动指向</li>
      <li>分歧并列三原则：各判什么 → 本报告取谁 + 理由 → 另一说留作什么</li>
      <li>多维断事五件套：结论 / 依据 / 术语解读 / 落到你身上 / 反例</li>
      <li>盘面影响总表八列 + 六档程度 + 六条通道；盘图三行脚注（读法/符号/F 编号对照）</li>
      <li>六附录：信号簇 / 被否分支 / 复核三问 / 检索留痕 / 五率自评 / 结论×字段矩阵</li>
      <li>字数不设限、段落 KEEP/IN/NEW、禁宿命词、禁内部层标签、禁删原文/白话/反例</li>
    </ul>
  </section>

  <footer class="gx-foot">
    <b>观其象，玩其辞，知其几。</b>
    爻狐涂知 · 报告设计系统 v1.0.0 · 冻结 2026-12-16。校验器：<code>python design-system/tools/validate_design_system.py</code>。本页由 <code>tools/build_preview.py</code> 生成，仅作规格总览；最终视觉以金标与设计系统令牌/组件注册表为准。
  </footer>
</main>
</body>
</html>
"""

out = os.path.join(BASE, "preview", "index.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(doc)
print("wrote", out, len(doc), "chars")
