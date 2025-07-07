# app/import_registry.py

import importlib
import inspect
import pkgutil
import logging
import inflect
from app import schemas, crud, models

logger = logging.getLogger("app.import_registry")
inflector = inflect.engine()

import_registry = {}

# Track mismatches
missing_registry = []
missing_schemas = []
missing_crud_fns = []

# Discover all model modules (e.g., app.models.samples, app.models.projects)
for _, module_name, _ in pkgutil.iter_modules(models.__path__, models.__name__ + "."):
    table_name = module_name.split(".")[-1]

    if table_name in ["__init__", "base_model"]:
        continue  # Skip utility modules

    singular = inflector.singular_noun(table_name) or table_name
    expected_schema = singular.capitalize() + "Create"
    expected_crud_fn = f"create_{singular}"

    try:
        # Load schema module
        schema_mod = importlib.import_module(f"{schemas.__name__}.{table_name}")
        schema_class = getattr(schema_mod, expected_schema, None)
        if not schema_class:
            missing_schemas.append((table_name, expected_schema))
            continue
    except ModuleNotFoundError:
        missing_schemas.append((table_name, f"(no module {table_name})"))
        continue

    # Load corresponding CRUD function
    create_fn = getattr(crud, expected_crud_fn, None)
    if not create_fn:
        missing_crud_fns.append((table_name, expected_crud_fn))
        continue

    # Register in import_registry
    import_registry[table_name] = {
        "schema": schema_class,
        "create_fn": create_fn,
    }

# Log issues
if missing_schemas:
    logger.warning("⚠️ Missing Create schemas:")
    for name, expected in missing_schemas:
        logger.warning(f"  - {name}: expected '{expected}'")

if missing_crud_fns:
    logger.warning("⚠️ Missing CRUD create functions:")
    for name, expected in missing_crud_fns:
        logger.warning(f"  - {name}: expected function '{expected}' in crud.py")

# Final report
if not import_registry:
    logger.warning("⚠️ No valid imports found in import_registry!")
else:
    logger.info(f"✅ Loaded import_registry with {len(import_registry)} tables.")
