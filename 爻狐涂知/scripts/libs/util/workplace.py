# -*- coding: utf-8 -*-
"""统一解析技能运行产物目录，避免写入只读的技能安装目录。"""
import os

_SKILL_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))


def _ancestors(path):
    path = os.path.abspath(path)
    while True:
        yield path
        parent = os.path.dirname(path)
        if parent == path:
            return
        path = parent


def _inside(path, root):
    try:
        return os.path.commonpath((path, root)) == root
    except ValueError:
        return False


def _git_root(path):
    for folder in _ancestors(path):
        if os.path.exists(os.path.join(folder, ".git")):
            return folder
    return None


def _existing_workplace(start, skip_root=None):
    for folder in _ancestors(start):
        for name in ("workplace", "Workplace"):
            candidate = os.path.abspath(os.path.join(folder, name))
            if not os.path.isdir(candidate):
                continue
            # 仓库内的 workplace 不作为运行工作区（统一用仓库上一级的主 Workplace）
            if skip_root and _inside(candidate, skip_root):
                continue
            return candidate
    return None


def workplace_dir():
    """返回当前工作区的 Workplace；只定位目录，不在技能目录里创建目录。"""
    configured = os.environ.get("YAOHU_WORKPLACE", "").strip()
    if configured:
        return os.path.abspath(os.path.expanduser(configured))

    cwd = os.path.abspath(os.getcwd())
    repo_root = _git_root(_SKILL_ROOT)
    found = _existing_workplace(cwd, skip_root=repo_root)
    if found:
        return found

    if not _inside(cwd, _SKILL_ROOT):
        return os.path.join(cwd, "workplace")

    # 从技能/仓库目录启动时，统一用仓库上一级的主 Workplace（不写入技能仓库内）
    found = _existing_workplace(_SKILL_ROOT, skip_root=repo_root)
    if found:
        return found
    if repo_root:
        return os.path.join(os.path.dirname(repo_root), "workplace")
    return os.path.join(os.path.expanduser("~"), "workplace")


def output_dir(*parts):
    """返回 Workplace 下的产物子目录。"""
    return os.path.join(workplace_dir(), *parts) if parts else workplace_dir()


def output_path(path, *parts):
    """相对路径落到 Workplace；绝对路径尊重调用方的显式指定。"""
    path = os.path.expanduser(os.fspath(path))
    if os.path.isabs(path):
        return os.path.normpath(path)
    base = os.path.abspath(output_dir(*parts))
    resolved = os.path.abspath(os.path.join(base, path))
    if not _inside(resolved, base):
        raise ValueError("相对输出路径不能跳出 Workplace")
    return resolved
