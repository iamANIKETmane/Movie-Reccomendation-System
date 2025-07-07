import importlib
import inspect
import pkgutil
from app import schemas, crud

import_registry = {}

# Discover all schema modules (e.g., app.schemas.samples, app.schemas.projects)
for _, module_name, _ in pkgutil.iter_modules(schemas.__path__, schemas.__name__ + "."):
    try:
        mod = importlib.import_module(module_name)
        table_name = module_name.split(".")[-1]  # e.g., "samples"
        schema_name = table_name.capitalize() + "Create"  # e.g., "SampleCreate"

        # Find schema class
        schema_class = getattr(mod, schema_name, None)
        create_fn_name = f"create_{table_name}"
        create_fn = getattr(crud, create_fn_name, None)

        if schema_class and create_fn:
            import_registry[table_name] = {
                "schema": schema_class,
                "create_fn": create_fn,
            }
    except Exception as e:
        print(f"⚠️ Skipping {module_name}: {e}")
