"""Pydantic schema package exposing data models.

Auto-discovers Pydantic ``BaseModel`` subclasses defined in sibling modules and
re-exports them at the package level for convenient imports, e.g.::

    from app.schemas import Sample, Project

Modules remain accessible via attribute access (``app.schemas.samples``), but
``__all__`` only contains schema class names to make ``from app.schemas import *``
behave as expected.
"""

from __future__ import annotations

import importlib
import pkgutil
from inspect import isclass
from typing import List

from pydantic import BaseModel


def _is_schema(candidate: object) -> bool:
    if not isclass(candidate):
        return False
    try:
        return issubclass(candidate, BaseModel) and candidate is not BaseModel
    except TypeError:
        return False


__all__: List[str] = []

for _, module_name, _ in pkgutil.iter_modules(__path__):
    module = importlib.import_module(f"{__name__}.{module_name}")

    # Keep modules importable as attributes (e.g., app.schemas.samples)
    globals()[module_name] = module

    # Re-export Pydantic BaseModel subclasses defined in the module
    exported = [
        attr_name
        for attr_name, attr_value in vars(module).items()
        if _is_schema(attr_value)
    ]

    for attr_name in exported:
        globals()[attr_name] = getattr(module, attr_name)

    __all__.extend(exported)

__all__.sort()
