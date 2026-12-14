# -*- coding: utf-8 -*-
"""文档路径守护测试：SKILL.md / docs / references 里引用的 libs 模块路径必须真实存在。

背景：文件分层重构（libs 扁平 → pan/judge/gate/lifa/regress/util 子目录）后，
文档引用一度大量漂移成死路径（如 libs/case_search.py 实为 libs/util/case_search.py），
且回归测试直接 import 新路径、完全拦不住文档腐烂。本测试把「文档引用的每个
libs/xxx.py 都必须能在 scripts/libs 树下按精确相对路径找到」固化成硬 gate。

规则：
  1. `scripts/libs/<mod>.py` 与 `libs/<mod>.py` 都解析到 scripts/libs/<mod>.py，须存在
     （子目录引用如 `libs/data/` 按目录存在性判定）；
  2. `libs/<mod>.方法`（如 libs/pan/bazi_json.enumerate_range）解析到 scripts/libs/<mod>.py；
  3. 顶层非 .py 文件（README / LICENSE，全大写）不参与校验；
  4. `examples/<相对路径>.md` 必须真实存在（含通配符 `*` 的写法不校验）；
  5. 裸样板文件名（如 `15_射覆_厚解读.md`、`01_六爻_用户版.md`）按 `docs/解读层标准.md`
     第十节约定，须在 examples/{厚解读,用户版}/ 下存在。

运行: python tests/doc_path_test.py
"""
import re
import os
import sys
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.abspath(os.path.join(HERE, ".."))
SCRIPTS = os.path.join(SKILL, "scripts")

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

# 模块路径：小写字母/下划线开头，可多级（pan/bazi_json）。全大写的 README/LICENSE 天然被排除。
_PAT = re.compile(r"(?:scripts/)?libs/([a-z_][a-z_0-9]*(?:/[a-z_][a-z_0-9]*)*)")
# scripts/ 顶层脚本（cast.py、classical_search.py 等）
_TOP = re.compile(r"scripts/([a-z_][a-z_0-9]*\.py)")
# examples/ 下的具体文件引用（排除含 * 的通配写法，如 examples/*_FCFV样例.md）
_EX = re.compile(r"examples/([^\s`）)，。；、|*]+\.md)")
# 裸样板文件名（不带 examples/ 前缀，如 `15_射覆_厚解读.md`）；前面紧跟 / 的属 _EX 管辖，此处排除
_BARE = re.compile(r"(?<![A-Za-z0-9_/])(\d{2}_[^\s`）)，。；、|*/]+?_(?:厚解读版?|用户版)\.md)")
_SAMPLE_DIRS = ("厚解读", "用户版")


def _doc_files():
    fps = [os.path.join(SKILL, "SKILL.md")]
    fps += glob.glob(os.path.join(SKILL, "docs", "*.md"))
    fps += glob.glob(os.path.join(SKILL, "references", "*.md"))
    return fps


def scan_dead_refs():
    """返回死引用列表 [(来源文件, 引用原文, 期望路径)]。"""
    dead = []
    for fp in _doc_files():
        txt = open(fp, encoding="utf-8").read()
        for m in _PAT.finditer(txt):
            mod = m.group(1)
            target = os.path.join(SCRIPTS, "libs", *mod.split("/")) + ".py"
            # 也允许引用整个子目录（如 libs/data/），此时按目录存在性判定
            as_dir = os.path.join(SCRIPTS, "libs", *mod.split("/"))
            if not os.path.exists(target) and not os.path.isdir(as_dir):
                dead.append((os.path.basename(fp), m.group(0), os.path.relpath(target, SKILL)))
        for m in _TOP.finditer(txt):
            name = m.group(1)
            target = os.path.join(SCRIPTS, name)
            if not os.path.exists(target):
                dead.append((os.path.basename(fp), m.group(0), os.path.relpath(target, SKILL)))
        for m in _EX.finditer(txt):
            target = os.path.join(SKILL, "examples", *m.group(1).split("/"))
            if not os.path.exists(target):
                dead.append((os.path.basename(fp), m.group(0), os.path.relpath(target, SKILL)))
        for m in _BARE.finditer(txt):
            name = m.group(1)
            cands = [os.path.join(SKILL, "examples", d, name) for d in _SAMPLE_DIRS]
            if not any(os.path.exists(c) for c in cands):
                dead.append((os.path.basename(fp), m.group(0), os.path.relpath(cands[0], SKILL)))
    return dead


def main():
    dead = scan_dead_refs()

    _PASS = _FAIL = 0
    print("[文档] 路径引用必须真实存在（libs 模块 / scripts 脚本 / examples 样板）")

    total_refs = 0
    for fp in _doc_files():
        txt = open(fp, encoding="utf-8").read()
        total_refs += len(_PAT.findall(txt)) + len(_TOP.findall(txt)) + len(_EX.findall(txt)) + len(_BARE.findall(txt))

    ok = len(dead) == 0
    _PASS += ok
    _FAIL += (not ok)
    print(f"  {'✓' if ok else '✗'} 死引用数: {len(dead)}（共扫描 {total_refs} 处引用 / {len(_doc_files())} 个文档）")

    if dead:
        print("\n死引用详情（文档里的路径指向不存在的文件）：")
        for fn, ref, want in sorted(dead):
            print(f"  {fn}: {ref}  → 期望 {want}")
    print(f"\n结果: {_PASS} 通过 / {_FAIL} 失败")
    sys.exit(1 if _FAIL else 0)


if __name__ == "__main__":
    main()
