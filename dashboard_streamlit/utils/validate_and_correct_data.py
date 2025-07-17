import uuid
import pandas as pd
from typing import Tuple, List, Dict, Any, Optional
from pydantic import BaseModel, ValidationError, create_model
from app.import_registry import import_registry
from typing import get_args, Union


def is_valid_uuid(value) -> bool:
    try:
        uuid.UUID(str(value))
        return True
    except (ValueError, TypeError):
        return False
    
def validate_and_correct_data(table_name: str, df: pd.DataFrame, auto_generate_uuids: bool = True, skip_invalid: bool = False):

    schema_class = import_registry[table_name]["schema"]
    valid_rows = []
    invalid_rows = []

    id_field_reassignment_suggestions = []

    for field_name, field_info in schema_class.model_fields.items():
        field_name_lower = field_name.lower().replace(" ", "_")

        if field_name_lower.endswith("_id") and field_name in df.columns:
            base_name = field_name_lower[:-3]

            # Value in the first row, for user context
            example_value = df[field_name].iloc[0]

            # Try to find related *_name field
            suggested_name_fields = [
                col for col in df.columns
                if base_name in col.lower() and "name" in col.lower()
            ]

            suggestion = {
                "field_name": field_name,
                "example_value": example_value,
                "row_index": 0,
                "suggested_name_fields": suggested_name_fields,
            }

            id_field_reassignment_suggestions.append(suggestion)

        else:
            print(f"⚠️ Field '{field_name}' is an _id field with no corresponding *_name column in import.")

    return df, valid_rows, invalid_rows, id_field_reassignment_suggestions

def resolve_type(typ):
    """Unpack Optional[...] or Union[..., None] types."""
    if hasattr(typ, '__origin__') and typ.__origin__ is Union:
        args = [arg for arg in get_args(typ) if arg is not type(None)]
        return args[0] if args else str  # Default to str if NoneType only
    return typ