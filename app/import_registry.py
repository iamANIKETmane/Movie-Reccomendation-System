import importlib
import inspect
import pkgutil
from app import schemas, crud

import_registry = {}
missing_schemas = []
missing_crud = []

# Discover all schema modules (e.g., app.schemas.samples, etc.)
for _, module_name, _ in pkgutil.iter_modules(schemas.__path__, schemas.__name__ + "."):
    try:
        mod = importlib.import_module(module_name)
        table_name = module_name.split(".")[-1]  # e.g., "samples"

        schema_name = table_name.capitalize() + "Create"  # e.g., "SampleCreate"
        schema_class = getattr(mod, schema_name, None)

        create_fn_name = f"create_{table_name}"  # e.g., "create_samples"
        create_fn = getattr(crud, create_fn_name, None)

        if not schema_class:
            missing_schemas.append((table_name, schema_name))
        if not create_fn:
            missing_crud.append((table_name, create_fn_name))

        if schema_class and create_fn:
            import_registry[table_name] = {
                "schema": schema_class,
                "create_fn": create_fn,
            }

    except Exception as e:
        print(f"⚠️ Error loading schema module {module_name}: {e}")

# Report issues
if missing_schemas:
    print("⚠️ Missing schema definitions:")
    for table, schema in missing_schemas:
        print(f"  - Table '{table}': expected schema '{schema}'")

if missing_crud:
    print("⚠️ Missing CRUD functions:")
    for table, fn in missing_crud:
        print(f"  - Table '{table}': expected function '{fn}' in app.crud")

# Optional: raise exception if critical
# if missing_schemas or missing_crud:
#     raise RuntimeError("Import registry incomplete. See warnings above.")
