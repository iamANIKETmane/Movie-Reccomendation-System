"""SQLAlchemy base declarative setup and model imports."""

from __future__ import annotations

import importlib
import pkgutil
from inspect import isclass
from typing import List

from sqlalchemy.orm import declarative_base

from .base_model import BaseModel

Base = declarative_base(cls=BaseModel)


def _is_model(candidate: object) -> bool:
    if not isclass(candidate):
        return False
    try:
        return issubclass(candidate, Base) and candidate is not Base
    except TypeError:
        return False


__all__: List[str] = []

for _, module_name, _ in pkgutil.iter_modules(__path__):
    if module_name == "base_model":
        continue

    module = importlib.import_module(f"{__name__}.{module_name}")

    exported = [
        attr_name
        for attr_name, attr_value in vars(module).items()
        if _is_model(attr_value)
    ]

    for attr_name in exported:
        globals()[attr_name] = getattr(module, attr_name)

    __all__.extend(exported)
