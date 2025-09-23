"""Discover CRUD/schema/model triples and expose them via a registry.

Purpose:
    Dynamically wire together schemas, models, and CRUD helpers so routers
    and background jobs can perform generic operations without hard-coding
    module names.

Usage:
    from app.import_registry import import_registry
    samples_config = import_registry['samples']

Key Sections:
    - Module discovery: walks app.schemas to infer names and imports.
    - Missing trackers: record gaps to help diagnose configuration issues.
    - Registry population: stores model/schema/functions and metadata such as fields.
"""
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
def _pascalize(name: str) -> str:
    """Convert snake_case to PascalCase (e.g., sample_event -> SampleEvent)."""
    return "".join(part.capitalize() for part in name.split("_"))


SKIP_MODULES = {"qc", "storage"}  # multi-entity namespaces not suitable for generic import

for _, module_name, _ in pkgutil.iter_modules(schemas.__path__, schemas.__name__ + "."):
    try:
        mod = importlib.import_module(module_name)
        table_name = module_name.split(".")[-1]  # e.g., "samples"

        # Skip namespaces that aggregate multiple schema classes; they are not
        # imported via the generic /api/import/{table} path.
        if table_name in SKIP_MODULES:
            continue
        singular = inflector.singular_noun(table_name) or table_name
        class_name = _pascalize(singular)

        expected_names = {
            "schema": f"{class_name}Create",
            "model": class_name,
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
        print(f"Warning: Error loading schema module {module_name}: {e}")

# Report any missing definitions but do not halt application startup.  The
# registry will still be populated with the tables that could be resolved.
if missing_models:
    logger.warning("Missing model definitions:")
    for table, model in missing_models:
        logger.warning("  - Table '%s': expected model class '%s' in app.models.%s", table, model, table)

if missing_schemas:
    logger.warning("Missing schema definitions:")
    for table, schema in missing_schemas:
        logger.warning("  - Table '%s': expected schema '%s' in app.schemas.%s", table, schema, table)

if missing_crud:
    logger.warning("Missing CRUD functions:")
    for table, fn in missing_crud:
        logger.warning("  - Table '%s': expected function '%s' in app.crud", table, fn)

logger.info("Import registry loaded with %d table(s).", len(import_registry))

# Do not raise an exception if some definitions are missing.  This allows
# partial functionality (e.g., importing known tables) while highlighting
# configuration issues via the log above.

