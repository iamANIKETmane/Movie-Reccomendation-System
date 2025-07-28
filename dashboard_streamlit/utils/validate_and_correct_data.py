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
    
def validate_and_correct_data(
    table_name: str,
    df: pd.DataFrame,
    auto_generate_uuids: bool = True,
    skip_invalid: bool = False,
) -> tuple[pd.DataFrame, list[dict], list[dict], list[dict]]:
    """
    Validate and optionally correct imported data for a given table.

    Parameters
    ----------
    table_name: str
        Name of the table as registered in `import_registry`.
    df: pd.DataFrame
        The DataFrame containing user-imported data.
    auto_generate_uuids: bool
        If True, automatically replace invalid UUID values in *_id fields with new UUIDs.
    skip_invalid: bool
        If True, drop rows that fail validation after attempted corrections.  If False,
        invalid rows will be returned in `invalid_rows` for the UI to display.

    Returns
    -------
    cleaned_df: pd.DataFrame
        A potentially mutated copy of `df` with invalid UUIDs corrected.
    valid_rows: list[dict]
        List of dictionaries representing rows that fully pass validation.
    invalid_rows: list[dict]
        List of dictionaries representing rows that still fail validation after correction.
    id_reassignment_suggestions: list[dict]
        A list of suggestions for columns ending with `_id` that contained non-UUID data.
        Each suggestion contains the field name, an example invalid value, and a list of
        candidate *_name columns that could hold this data instead.

    Notes
    -----
    This function uses Pydantic validation via the registered schema class
    to validate each row.  For fields ending with `_id` that contain
    non-UUID values, a new UUID will be generated if `auto_generate_uuids`
    is True.  Suggestions for reassigning non-UUID data to corresponding
    name columns are collected and returned for UI handling.
    """
    schema_class = import_registry[table_name]["schema"]

    cleaned_df = df.copy()
    valid_rows: list[dict] = []
    invalid_rows: list[dict] = []
    id_field_reassignment_suggestions: list[dict] = []

    # Identify columns ending with '_id' present in the dataframe
    id_columns = [col for col in cleaned_df.columns if col.lower().endswith("_id")]

    for col in id_columns:
        # Skip if column is entirely null/empty
        if cleaned_df[col].dropna().empty:
            continue
        # Check if any non-null values are not valid UUIDs
        first_invalid_example: Optional[str] = None
        for val in cleaned_df[col].dropna():
            if not is_valid_uuid(val):
                first_invalid_example = str(val)
                break
        if first_invalid_example is not None:
            # Suggest name fields that may correspond to this id field
            base = col[:-3].lower()
            suggested_name_fields = [c for c in cleaned_df.columns if base in c.lower() and "name" in c.lower()]
            id_field_reassignment_suggestions.append(
                {
                    "field_name": col,
                    "example_value": first_invalid_example,
                    "row_index": 0,
                    "suggested_name_fields": suggested_name_fields,
                }
            )
            if auto_generate_uuids:
                # Replace all invalid values in this column with new UUID strings
                cleaned_df[col] = cleaned_df[col].apply(
                    lambda x: str(uuid.uuid4()) if (pd.notnull(x) and not is_valid_uuid(x)) else x
                )

    # Validate each row using the Pydantic schema.  Collect valid and invalid rows.
    for idx, record in cleaned_df.iterrows():
        record_dict = record.to_dict()
        try:
            # This will raise if any field fails validation (e.g., wrong type)
            schema_class(**record_dict)
            valid_rows.append(record_dict)
        except ValidationError:
            if skip_invalid:
                continue
            invalid_rows.append(record_dict)

    return cleaned_df, valid_rows, invalid_rows, id_field_reassignment_suggestions

def resolve_type(typ):
    """Unpack Optional[...] or Union[..., None] types."""
    if hasattr(typ, '__origin__') and typ.__origin__ is Union:
        args = [arg for arg in get_args(typ) if arg is not type(None)]
        return args[0] if args else str  # Default to str if NoneType only
    return typ