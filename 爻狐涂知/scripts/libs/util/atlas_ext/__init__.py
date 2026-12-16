# -*- coding: utf-8 -*-
"""术法专属图鉴扩展包：每个术法一个独立模块 <slug>.py。

模块契约：
  CSS_V2: str      —— 专属 CSS 常量（仅当渲染该术法时追加到 ART_CSS 之后）
  polish(soup)     —— 后置补齐变换（在通用 TRANSFORMS / report_art.enrich 之后执行）

加载失败（缺模块 / 语法错）时由调用方兜底，不阻断报告渲染。
"""
import importlib
import sys

_CACHE = {}


def module_for(slug):
    slug = str(slug or "").strip()
    if not slug:
        return None
    if slug in _CACHE:
        return _CACHE[slug]
    mod = None
    for pkg in ("util.atlas_ext", "libs.util.atlas_ext"):
        try:
            mod = importlib.import_module("%s.%s" % (pkg, slug))
            break
        except ModuleNotFoundError:
            continue
        except Exception as exc:  # noqa: BLE001
            sys.stderr.write("[atlas_ext] 加载 %s 失败：%s\n" % (slug, exc))
            break
    _CACHE[slug] = mod
    return mod


def css_for(slug):
    mod = module_for(slug)
    return getattr(mod, "CSS_V2", "") if mod is not None else ""


def polish(slug, soup):
    mod = module_for(slug)
    fn = getattr(mod, "polish", None) if mod is not None else None
    if callable(fn):
        return fn(soup)
    return None
