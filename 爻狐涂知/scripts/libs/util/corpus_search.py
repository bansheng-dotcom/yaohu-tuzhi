# -*- coding: utf-8 -*-
"""典籍检索统一层：优先 FTS5 索引，索引未建/不可用时回退同一套线性扫描。

返回条目统一为 {"book", "line", "ref", "text"}（ref = "书名:行号"）。
MCP search_classics 与 scripts/classical_search.py 共用本模块，避免三套实现各自演化。
"""
import os
import re

try:
    from util import corpus as _corpus
except ImportError:  # 作为顶层脚本/lib 目录直跑时
    import corpus as _corpus


def book_name(filename):
    """[易藏] 三命通会.txt -> 三命通会；无分类前缀则去 .txt。"""
    stem = filename[:-4] if filename.endswith(".txt") else filename
    m = re.match(r"^\[[^\]]+\]\s*(.+)$", stem)
    return m.group(1) if m else stem


def linear_search(query, book=None, limit=5, root=None, max_text=200):
    """全库逐行扫描（无索引时的回退实现）。"""
    out = []
    if not root or not os.path.isdir(root) or not query:
        return out
    for dirpath, _dirs, files in os.walk(root):
        for fn in sorted(files):
            if not fn.endswith(".txt"):
                continue
            name = book_name(fn)
            if book and book not in name:
                continue
            try:
                with open(os.path.join(dirpath, fn), encoding="utf-8", errors="ignore") as f:
                    for i, line in enumerate(f, 1):
                        if query in line:
                            text = line.strip()
                            if max_text:
                                text = text[:max_text]
                            out.append({"book": name, "line": i,
                                        "ref": f"{name}:{i}", "text": text})
                            if len(out) >= limit:
                                return out
            except OSError:
                continue
    return out


def search(query, book=None, limit=5, root=None, max_text=200):
    """统一入口：有 fts.db 走 FTS5，否则走线性扫描；book 按书名子串过滤。"""
    root = root or _corpus.resolve()
    if not root or not os.path.isdir(root):
        return []
    try:
        try:
            from util import fts_index
        except ImportError:
            import fts_index
        if os.path.exists(fts_index.DB):
            rows = fts_index.search(query, limit=limit if not book else max(limit * 5, 20),
                                    book=None)
            if rows and not any("error" in r for r in rows):
                out = []
                for r in rows:
                    name = r.get("book") or ""
                    if book and book not in name:
                        continue
                    ln = r.get("line")
                    text = re.sub(r"</?b>", "", r.get("snippet") or r.get("text") or "")
                    if max_text:
                        text = text[:max_text]
                    out.append({"book": name, "line": ln,
                                "ref": r.get("ref") or f"{name}:{ln}",
                                "text": text})
                    if len(out) >= limit:
                        break
                return out
    except Exception:  # noqa: BLE001 — 索引异常时回退线性
        pass
    return linear_search(query, book=book, limit=limit, root=root, max_text=max_text)
