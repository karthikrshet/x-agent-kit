"""Compatibility shims.

twitter-text-parser loads its emoji table with ``pkg_resources``, which newer
setuptools releases no longer ship. When it's missing, provide the one function
it needs, backed by importlib.resources, so exact X character counting keeps
working on any Python/setuptools version.
"""

from __future__ import annotations

import sys
import types


def ensure_pkg_resources() -> None:
    try:
        import pkg_resources  # noqa: F401
        return
    except Exception:
        pass

    import importlib.util
    from pathlib import Path

    def resource_string(package: str, name: str) -> bytes:
        # `package` may be a module name (e.g. "twitter_text.regexp.emoji"); resolve its folder
        # from the module's file, which works on every Python version.
        mod = sys.modules.get(package)
        origin = getattr(mod, "__file__", None) or importlib.util.find_spec(package).origin
        return (Path(origin).parent / name).read_bytes()

    shim = types.ModuleType("pkg_resources")
    shim.resource_string = resource_string  # type: ignore[attr-defined]
    sys.modules["pkg_resources"] = shim
