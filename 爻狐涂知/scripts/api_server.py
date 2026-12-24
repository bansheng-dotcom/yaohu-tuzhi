# -*- coding: utf-8 -*-
"""爻狐涂知 HTTP 服务（P2）：把起盘与质检包成可访问 API。

依赖：fastapi + uvicorn（`pip install yaohu-tuzhi[api]` 或 pip install fastapi uvicorn）
  未安装时本脚本会明确报错退出，不静默降级。

端点：
  GET  /health                     健康检查
  GET  /api/methods                支持的术法清单
  POST /api/cast                   起盘（返回盘面事实层 JSON）
  POST /api/review                 断语结构化质检
  POST /api/cross                  多术互参合并报告（读多份单术报告 → md/html + cross.json）
  POST /api/cross/outcome          多术互参后验登记（预注册结论回填实际结果）
  GET  /                           极简排盘页（表单 → /api/cast）

启动：
  uvicorn scripts.api_server:app --reload --port 8000
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "libs"))

try:
    from fastapi import FastAPI, HTTPException
    from fastapi.responses import HTMLResponse
    from pydantic import BaseModel
except ImportError:  # pragma: no cover
    sys.stderr.write("未安装 fastapi/uvicorn：pip install fastapi uvicorn\n")
    raise SystemExit(2)

app = FastAPI(title="爻狐涂知 API", version="1.23.2",
              description="确定性起盘 + 断语质检。仅供传统文化研究，不构成决策依据。")

METHODS = ["bazi", "ziwei", "liuyao", "qimen", "liuren", "meihua", "xiaoliuren",
           "jinkoujue", "taiyi", "qizheng", "fengshui", "zeri"]


class CastReq(BaseModel):
    method: str
    time: str | None = None
    question: str | None = None
    direction: str | None = None
    seed: int | None = None
    y: int | None = None
    m: int | None = None
    d: int | None = None
    h: int | None = None
    gender: int | None = 1
    lon: float | None = None
    nums: list[int] | None = None


class ReviewReq(BaseModel):
    payload: dict
    pan_json: dict | None = None


class CrossReq(BaseModel):
    reports: list[str]
    question: str | None = None
    moment: str | None = None
    out_prefix: str | None = None
    allow_mismatch: bool = False
    gate: bool = True


class CrossOutcomeReq(BaseModel):
    source: str
    actual: str = ""
    verdict: str = "待验"
    note: str | None = None


def _dt(s):
    """解析时间（统一走 util.dispatch，非法时间转 400）。"""
    from util import dispatch
    try:
        return dispatch.parse_time(s)
    except ValueError as e:
        raise HTTPException(400, str(e))


def _cast(req):
    from util import dispatch
    m = req.method
    params = {"time": req.time, "question": req.question, "direction": req.direction,
              "seed": req.seed, "y": req.y, "m": req.m, "d": req.d, "h": req.h,
              "gender": req.gender, "lon": req.lon, "nums": req.nums}
    try:
        return dispatch.cast_pan(m, params)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/health")
def health():
    return {"status": "ok", "version": app.version}


@app.get("/api/methods")
def methods():
    return {"methods": METHODS}


@app.post("/api/cast")
def cast_api(req: CastReq):
    if req.method not in METHODS:
        raise HTTPException(400, f"method 必须是 {METHODS}")
    return _cast(req)


@app.post("/api/review")
def review_api(req: ReviewReq):
    from gate import review
    return review.review_structured(req.payload, pan_json=req.pan_json)


@app.post("/api/cross")
def cross_api(req: CrossReq):
    from util import cross_report
    try:
        res = cross_report.build(
            req.reports, out_prefix=req.out_prefix, question=req.question or "",
            moment=req.moment or "", gate=bool(req.gate),
            allow_mismatch=bool(req.allow_mismatch))
    except ValueError as e:
        raise HTTPException(400, str(e))
    import json as _json
    with open(res["json"], encoding="utf-8") as f:
        summary = _json.load(f)
    return {"html": res["html"], "md": res["md"], "draft": res["draft"],
            "json": res["json"], "summary": summary}


@app.post("/api/cross/outcome")
def cross_outcome_api(req: CrossOutcomeReq):
    from util import cross_report
    try:
        return cross_report.record_outcome(req.source, actual=req.actual,
                                           verdict=req.verdict, note=req.note or "")
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/", response_class=HTMLResponse)
def index():
    opts = "".join(f"<option value='{m}'>{m}</option>" for m in METHODS)
    return f"""<!doctype html><html lang="zh"><meta charset="utf-8">
<title>爻狐涂知 API</title>
<style>body{{font:15px/1.6 system-ui;max-width:720px;margin:40px auto;padding:0 16px;
background:#faf8f4;color:#2b2b2b}}select,input,button{{padding:6px 10px;font-size:15px}}
pre{{background:#fff;border:1px solid #e5e0d8;padding:12px;overflow:auto;max-height:60vh}}</style>
<h2>爻狐涂知 · 确定性起盘</h2>
<p>仅供传统文化研究，不构成任何决策依据。</p>
<select id="m">{opts}</select>
<input id="t" placeholder="2026-10-07 10:00（可空）">
<button onclick="go()">起盘</button>
<pre id="out">（结果）</pre>
<script>
async function go(){{
  const m=document.getElementById('m').value, t=document.getElementById('t').value;
  const r=await fetch('/api/cast',{{method:'POST',headers:{{'Content-Type':'application/json'}},
    body:JSON.stringify({{method:m,time:t||null}})}});
  document.getElementById('out').textContent=JSON.stringify(await r.json(),null,2);
}}
</script></html>"""


