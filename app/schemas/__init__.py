"""Pydantic schema package exposing data models."""

from __future__ import annotations

import importlib
import pkgutil
from typing import List

__all__: List[str] = []

for _, module_name, _ in pkgutil.iter_modules(__path__):
    module = importlib.import_module(f"{__name__}.{module_name}")
    globals()[module_name] = module
    __all__.append(module_name)

__all__.sort()
