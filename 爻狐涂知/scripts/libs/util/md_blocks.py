# -*- coding: utf-8 -*-
"""底稿预检共用模块：Markdown 切块/表格解析与公共常量。

draft_preflight（十术通用）与 zeri_preflight（择日专项）共用本模块，避免同一
套块切分、表格解析与常量复制两份导致口径漂移。
"""
import re

HOUR_ZHI = "子丑寅卯辰巳午未申酉戌亥"
ALLOWED_DEGREES = {"决定", "修正", "刻度", "取象", "不适用", "无影响"}
# 择日预检使用的基础框线字符集；通用预检在 BOX_CHARS_FULL 中额外含圆角与重线
BOX_CHARS = "│┌┐└┘─├┤┬┴┼━┃┏┓┗┛═║"
BOX_CHARS_FULL = "│┌┐└┘─├┤┬┴┼━┃┏┓┗┛═║╭╮╰╯┼"


def clean(s):
    return re.sub(r"[*`]", "", s or "").strip()


def plain(s):
    return re.sub(r"\s+", "", clean(s))


def lines(text):
    return text.splitlines()


def find_head(lines_, pat):
    for i, ln in enumerate(lines_):
        if re.match(pat, ln):
            return i
    return -1


def block_at(lines_, i):
    lvl = len(re.match(r"^(#+)", lines_[i]).group(1))
    j = i + 1
    while j < len(lines_):
        m = re.match(r"^(#+)\s", lines_[j])
        if m and len(m.group(1)) <= lvl:
            break
        j += 1
    return "\n".join(lines_[i:j])


def block(text, pat):
    lines_ = lines(text)
    i = find_head(lines_, pat)
    return "" if i < 0 else block_at(lines_, i)


def sub_block(text, num):
    """取 `### <num>` 小节（到下一个 ## / ### 为止）。"""
    return block(text, r"^###\s+" + re.escape(num) + r"\b")


def tables(blk):
    """抽出块内所有 Markdown 表格：[[header, row, ...], ...]。"""
    out, cur = [], []
    for ln in blk.splitlines():
        s = ln.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells):
                continue
            cur.append(cells)
        else:
            if cur:
                out.append(cur)
                cur = []
    if cur:
        out.append(cur)
    return out
