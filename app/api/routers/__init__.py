"""Aggregate all FastAPI routers under a single APIRouter."""

import importlib
import pkgutil

from fastapi import APIRouter

router = APIRouter()

# Dynamically include all routers in this directory.
for _, module_name, _ in pkgutil.iter_modules(__path__):
    mod = importlib.import_module(f"{__name__}.{module_name}")
    if hasattr(mod, "router"):
        router.include_router(mod.router)
