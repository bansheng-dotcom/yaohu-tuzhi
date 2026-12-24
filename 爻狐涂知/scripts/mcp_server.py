# -*- coding: utf-8 -*-
"""爻狐涂知 MCP server（stdio，JSON-RPC 2.0，零三方依赖）。

暴露工具：
  cast_bazi / cast_ziwei / cast_liuyao / cast_qimen / cast_liuren / cast_meihua
  search_classics / review_output / cross_report / cross_outcome

设计原则：
- 只返回**盘面事实层 JSON**（与 cast.py --json 同 schema），断语仍由调用方模型生成，
  server 不替模型下吉凶判断（避免把「盘」和「断」混成不可核验的一坨）；
- 所有工具入参有 JSON Schema，出错返回 JSON-RPC error，不吐堆栈给用户。

用法：
  python scripts/mcp_server.py            # stdio 模式（Claude Desktop / Cursor 用）
  在客户端配置里写：
    {"mcpServers": {"yaohu-tuzhi": {"command": "python", "args": ["<repo>/爻狐涂知/scripts/mcp_server.py"]}}}
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "libs"))

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

PROTOCOL = "2024-11-05"
SERVER_INFO = {"name": "yaohu-tuzhi", "version": "1.23.2"}

TOOLS = [
    {"name": "cast_bazi", "description": "八字四柱排盘（盘面事实层 JSON）",
     "inputSchema": {"type": "object", "required": ["y", "m", "d"],
                     "properties": {"y": {"type": "integer"}, "m": {"type": "integer"},
                                    "d": {"type": "integer"}, "h": {"type": "integer", "default": 12},
                                    "mi": {"type": "integer", "default": 0},
                                    "ss": {"type": "integer", "default": 0},
                                    "gender": {"type": "integer", "default": 1,
                                               "description": "1男 0女"},
                                    "lon": {"type": "number", "description": "出生地经度，真太阳时校正"}}}},
    {"name": "cast_ziwei", "description": "紫微斗数命盘（盘面事实层 JSON）",
     "inputSchema": {"type": "object", "required": ["y", "m", "d", "h"],
                     "properties": {"y": {"type": "integer"}, "m": {"type": "integer"},
                                    "d": {"type": "integer"}, "h": {"type": "integer"},
                                    "gender": {"type": "integer", "default": 1}}}},
    {"name": "cast_liuyao", "description": "六爻摇卦 + 纳甲装卦（盘面事实层 JSON）",
     "inputSchema": {"type": "object",
                     "properties": {"question": {"type": "string", "default": "通用"},
                                    "seed": {"type": "integer", "description": "随机种子，可复现同一卦"},
                                    "time": {"type": "string", "description": "占时 YYYY-MM-DD HH:MM"}}}},
    {"name": "cast_qimen", "description": "奇门遁甲时家盘（盘面事实层 JSON）",
     "inputSchema": {"type": "object",
                     "properties": {"time": {"type": "string", "description": "占时 YYYY-MM-DD HH:MM"}}}},
    {"name": "cast_liuren", "description": "大六壬四课三传（盘面事实层 JSON）",
     "inputSchema": {"type": "object",
                     "properties": {"time": {"type": "string", "description": "占时 YYYY-MM-DD HH:MM"}}}},
    {"name": "cast_meihua", "description": "梅花易数时间起卦（盘面事实层 JSON）",
     "inputSchema": {"type": "object",
                     "properties": {"time": {"type": "string", "description": "占时 YYYY-MM-DD HH:MM"},
                                    "nums": {"type": "array", "items": {"type": "integer"},
                                             "description": "数字起卦，给 1-3 个数"}}}},
    {"name": "search_classics", "description": "典籍原文检索（返回书名:行号，可复核）",
     "inputSchema": {"type": "object", "required": ["query"],
                     "properties": {"query": {"type": "string"},
                                    "book": {"type": "string"},
                                    "limit": {"type": "integer", "default": 5}}}},
    {"name": "review_output", "description": "断语结构化质检（证据可回查 + 展示层泄漏）",
     "inputSchema": {"type": "object", "required": ["payload"],
                     "properties": {"payload": {"type": "object",
                                                "description": "duan-v1 结构化断语"},
                                    "pan_json": {"type": "object", "description": "盘面事实层 JSON"}}}},
    {"name": "cross_report", "description": "多术互参合并报告（读多份单术报告 → 一术一盘展卷 → 五维异同 → 融合三态 → md/html + cross.json）",
     "inputSchema": {"type": "object", "required": ["reports"],
                     "properties": {"reports": {"type": "array", "items": {"type": "string"},
                                                "description": "单术报告路径列表（.md/.html 成稿或底稿，至少 2 份）"},
                                    "question": {"type": "string"},
                                    "moment": {"type": "string", "description": "占时 YYYY-MM-DD HH:MM"},
                                    "out_prefix": {"type": "string", "description": "输出前缀（相对路径落 workplace/report）"},
                                    "allow_mismatch": {"type": "boolean", "default": False,
                                                       "description": "各术问事/占时不一致时是否放行（放行会写口径提示）"},
                                    "gate": {"type": "boolean", "default": True}}}},
    {"name": "cross_outcome", "description": "多术互参后验登记（把融合结论作为预注册回填实际结果）",
     "inputSchema": {"type": "object", "required": ["source", "verdict"],
                     "properties": {"source": {"type": "string", "description": "cross.json 路径或报告前缀"},
                                    "actual": {"type": "string"},
                                    "verdict": {"type": "string",
                                                "enum": ["命中", "部分命中", "未命中", "未知", "待验"]},
                                    "note": {"type": "string"}}}},
]


def _time(s):
    """解析时间字符串（统一走 util.dispatch，与 CLI/API 同口径）。"""
    from util import dispatch
    return dispatch.parse_time(s)


_CAST_METHODS = {
    "cast_bazi": "bazi",
    "cast_ziwei": "ziwei",
    "cast_liuyao": "liuyao",
    "cast_qimen": "qimen",
    "cast_liuren": "liuren",
    "cast_meihua": "meihua",
}


def _ctx():
    """起盘时屏蔽脚本的散文打印，只取结构化 JSON。"""
    import contextlib
    import io
    return contextlib.redirect_stdout(io.StringIO())


def _cast(name, args):
    from util import dispatch

    if name in _CAST_METHODS:
        return dispatch.cast_pan(_CAST_METHODS[name], args)
    if name == "search_classics":
        from util import corpus as _corpus
        root = _corpus.resolve()
        if not root:
            try:
                root = _corpus.txt_dir()
            except SystemExit:
                root = None
        hits = _search(args["query"], args.get("book"), args.get("limit", 5), root)
        return {"query": args["query"], "hits": hits}
    if name == "review_output":
        from gate import review
        return review.review_structured(args["payload"], pan_json=args.get("pan_json"))
    if name == "cross_report":
        from util import cross_report
        res = cross_report.build(
            args.get("reports") or [], out_prefix=args.get("out_prefix"),
            question=args.get("question") or "", moment=args.get("moment") or "",
            gate=bool(args.get("gate", True)),
            allow_mismatch=bool(args.get("allow_mismatch", False)))
        with open(res["json"], encoding="utf-8") as f:
            summary = json.load(f)
        return {"html": res["html"], "md": res["md"], "draft": res["draft"],
                "json": res["json"], "summary": summary}
    if name == "cross_outcome":
        from util import cross_report
        return cross_report.record_outcome(args.get("source") or "",
                                           actual=args.get("actual") or "",
                                           verdict=args.get("verdict") or "待验",
                                           note=args.get("note") or "")
    raise ValueError(f"未知工具：{name}")


def _search(query, book, limit, root):
    """典籍检索：统一走 util.corpus_search（FTS 优先、无索引回退线性扫描）。"""
    if not root or not os.path.isdir(root):
        return [{"error": "知识库未就位（设置 YAOHU_CORPUS 指向仓库根目录）"}]
    from util import corpus_search
    return corpus_search.search(query, book=book, limit=limit, root=root, max_text=200)


def handle(req):
    """处理单条 JSON-RPC 请求，返回响应 dict。"""
    rid = req.get("id")
    method = req.get("method")
    params = req.get("params") or {}

    def ok(result):
        return {"jsonrpc": "2.0", "id": rid, "result": result}

    def err(code, msg):
        return {"jsonrpc": "2.0", "id": rid, "error": {"code": code, "message": msg}}

    if method == "initialize":
        return ok({"protocolVersion": PROTOCOL, "serverInfo": SERVER_INFO,
                   "capabilities": {"tools": {}}})
    if method in ("notifications/initialized", "initialized"):
        return None
    if method == "tools/list":
        return ok({"tools": TOOLS})
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        try:
            result = _cast(name, args)
        except KeyError as e:
            return err(-32602, f"缺参数：{e}")
        except Exception as e:  # noqa: BLE001
            return err(-32603, f"{name} 执行失败：{e}")
        return ok({"content": [{"type": "text",
                                "text": json.dumps(result, ensure_ascii=False, default=str)}],
                   "structuredContent": result})
    return err(-32601, f"未实现的方法：{method}")


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None,
                                         "error": {"code": -32700, "message": "JSON 解析失败"}},
                                        ensure_ascii=False) + "\n")
            sys.stdout.flush()
            continue
        resp = handle(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False, default=str) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()


