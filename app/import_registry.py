import importlib
import pkgutil
from app import schemas, crud, models
import inflect
import logging

import_registry = {}
missing_schemas = []
missing_crud = []
missing_models = []

inflector = inflect.engine()
logger = logging.getLogger("app.import_registry")  # or use __name__ for per-file loggers

# Discover all schema modules (e.g., app.schemas.samples, etc.)
for _, module_name, _ in pkgutil.iter_modules(schemas.__path__, schemas.__name__ + "."):
    try:
        mod = importlib.import_module(module_name)
        table_name = module_name.split(".")[-1]  # e.g., "samples"
        singular = inflector.singular_noun(table_name) or table_name
        capitalized = singular.capitalize()

        expected_names = {
        "schema": f"{capitalized}Create",
        "model": capitalized,
        "create_fn": f"create_{singular}",
        "get_fn": f"get_{singular}",
        "list_fn": f"get_{table_name}",
        "delete_fn": f"delete_{singular}",
        }

        # --- Load from modules ---
        schema_class = getattr(mod, expected_names["schema"], None)
        create_fn = getattr(crud, expected_names["create_fn"], None)
        get_fn = getattr(crud, expected_names["get_fn"], None)
        list_fn = getattr(crud, expected_names["list_fn"], None)
        delete_fn = getattr(crud, expected_names["delete_fn"], None)

        # --- Load model class dynamically from models.<table_name> ---
        model_module_path = f"{models.__name__}.{table_name}"
        model_class = getattr(importlib.import_module(model_module_path), expected_names["model"], None)

        # --- Track missing components ---
        if not model_class:
            missing_models.append((table_name, expected_names["model"]))
        if not schema_class:
            missing_schemas.append((table_name, expected_names["schema"]))
        if not create_fn:
            missing_crud.append((table_name, expected_names["create_fn"]))
        if not get_fn:
            missing_crud.append((table_name, expected_names["get_fn"]))
        if not list_fn:
            missing_crud.append((table_name, expected_names["list_fn"]))
        if not delete_fn:
            missing_crud.append((table_name, expected_names["delete_fn"]))

        # --- Populate registry only if model, schema, and create function are present ---
        if model_class and schema_class and create_fn:
            import_registry[table_name] = {
                "model": model_class,
                "schema": schema_class,
                "create_fn": create_fn,
                "get_fn": get_fn,
                "list_fn": list_fn,
                "delete_fn": delete_fn,
        }
            
    except Exception as e:
        print(f"⚠️ Error loading schema module {module_name}: {e}")

# Report issues
if missing_models:
    print("⚠️ Missing model definitions:")
    for table, model in missing_models:
        print(f"  - Table '{table}': expected model class '{model}' in app.models.{table}")

if missing_schemas:
    print("⚠️ Missing schema definitions:")
    for table, schema in missing_schemas:
        print(f"  - Table '{table}': expected schema '{schema}' in app.schemas.{table}")

if missing_crud:
    print("⚠️ Missing CRUD functions:")
    for table, fn in missing_crud:
        print(f"  - Table '{table}': expected function '{fn}' in app.crud")

print(f"\n✅ Import registry loaded with {len(import_registry)} tables.")

# Optional: treat any missing item as a blocker
if missing_models or missing_schemas or missing_crud:
    raise RuntimeError("❌ Import registry incomplete. See warnings above.")

