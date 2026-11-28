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

    from importlib import resources

    def resource_string(package: str, name: str) -> bytes:
        return resources.files(package).joinpath(name).read_bytes()

    shim = types.ModuleType("pkg_resources")
    shim.resource_string = resource_string  # type: ignore[attr-defined]
    sys.modules["pkg_resources"] = shim
