import importlib
import pkgutil
from fastapi import APIRouter
from app.api import routers  # This is the package containing route modules

router = APIRouter()

# Discover all submodules in app.api (e.g., routes_samples)
for _, module_name, is_pkg in pkgutil.iter_modules(routers.__path__, routers.__name__ + "."):
    if not is_pkg:
        try:
            mod = importlib.import_module(module_name)
            if hasattr(mod, "router"):
                router.include_router(mod.router)
        except Exception as e:
            print(f"⚠️ Skipping module {module_name} due to error: {e}")
