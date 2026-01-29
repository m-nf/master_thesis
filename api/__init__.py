"""
api package initializer.

Keeps the package import-safe and exposes the `routers` subpackage for
convenient imports (e.g. `from api.routers import download`).
"""
from types import ModuleType
from typing import Optional

try:
    # Import the routers subpackage if available. This is intentionally
    # tolerant to allow importing `api` even if submodules are partially missing
    # during early development.
    from . import routers  # type: ignore
    _routers: Optional[ModuleType] = routers
except Exception:
    _routers = None  # type: ignore

__all__ = ["routers"]