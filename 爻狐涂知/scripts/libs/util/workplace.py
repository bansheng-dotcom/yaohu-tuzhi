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


def _existing_workplace(start):
    for folder in _ancestors(start):
        for name in ("workplace", "Workplace"):
            candidate = os.path.join(folder, name)
            if os.path.isdir(candidate):
                return os.path.abspath(candidate)
    return None


def workplace_dir():
    """返回当前工作区的 Workplace；只定位目录，不在技能目录里创建目录。"""
    configured = os.environ.get("YAOHU_WORKPLACE", "").strip()
    if configured:
        return os.path.abspath(os.path.expanduser(configured))

    cwd = os.path.abspath(os.getcwd())
    found = _existing_workplace(cwd)
    if found:
        return found

    if not _inside(cwd, _SKILL_ROOT):
        return os.path.join(cwd, "workplace")

    # 从技能目录启动时，优先复用项目工作区；本地仓库则取仓库上一级。
    found = _existing_workplace(_SKILL_ROOT)
    if found:
        return found
    for folder in _ancestors(_SKILL_ROOT):
        if os.path.exists(os.path.join(folder, ".git")):
            return os.path.join(os.path.dirname(folder), "workplace")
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
