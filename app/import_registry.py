import importlib
import inspect
import pkgutil
from app import models,schemas, crud
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Track mismatches
missing_registry = []
missing_schemas = []
missing_crud_fns = []

# Discover all model modules
for _, module_name, _ in pkgutil.iter_modules(models.__path__, models.__name__ + "."):
    table_name = module_name.split(".")[-1]  # e.g. samples
    expected_schema = table_name.capitalize() + "Create"
    expected_crud_fn = f"create_{table_name}"

    # Check import_registry
    if table_name not in import_registry:
        missing_registry.append(table_name)

    # Check schema
    try:
        schema_mod = importlib.import_module(f"{schemas.__name__}.{table_name}")
        schema_class = getattr(schema_mod, expected_schema, None)
        if not schema_class:
            missing_schemas.append((table_name, expected_schema))
    except ModuleNotFoundError:
        missing_schemas.append((table_name, f"(no module {table_name})"))

    # Check CRUD function
    create_fn = getattr(crud, expected_crud_fn, None)
    if not create_fn:
        missing_crud_fns.append((table_name, expected_crud_fn))

# Log all warnings
if missing_registry:
    logger.warning("⚠️ Missing entries in import_registry for: %s", ", ".join(missing_registry))

if missing_schemas:
    logger.warning("⚠️ Missing Create schemas:")
    for table, schema in missing_schemas:
        logger.warning("  - %s: expected '%s'", table, schema)

if missing_crud_fns:
    logger.warning("⚠️ Missing CRUD create functions:")
    for table, fn in missing_crud_fns:
        logger.warning("  - %s: expected function '%s' in crud.py", table, fn)

# Optional: raise exception in strict mode
STRICT = False
if STRICT and (missing_registry or missing_schemas or missing_crud_fns):
    raise RuntimeError("❌ import_registry validation failed. See warnings.")
