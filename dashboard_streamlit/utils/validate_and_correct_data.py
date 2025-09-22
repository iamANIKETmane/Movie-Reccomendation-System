"""Validate and tidy imported tabular data before persisting it.

Purpose:
    Convert user-provided CSV/Excel uploads into clean objects that
    conform to backend Pydantic schemas, generating UUIDs and
    highlighting problematic records along the way.

Usage:
    from dashboard_streamlit.utils.validate_and_correct_data import validate_and_correct_data

    cleaned_df, valid_rows, invalid_rows, id_suggestions, field_suggestions, missing = (
        validate_and_correct_data('samples', dataframe)
    )

Key Sections:
    - validate_and_correct_data: main workflow that manipulates the
      uploaded DataFrame and reports validation outcomes.
    - resolve_type: unwraps typing constructs when inspecting schema fields.
    - get_required_fields: helper to list required fields for highlighting.
"""
import uuid
import pandas as pd
from typing import Tuple, List, Dict, Any, Optional, Union, get_args
from pydantic import ValidationError
from app.import_registry import import_registry
from app.utils.uuid_helpers import is_valid_uuid, parse_uuid, stringify_uuid


def validate_and_correct_data(
    table_name: str,
    df: pd.DataFrame,
    auto_generate_uuids: bool = True,
    skip_invalid: bool = False,
) -> Tuple[
    pd.DataFrame,             # cleaned_df
    List[dict],               # valid_rows
    List[dict],               # invalid_rows
    List[Dict[str, Any]],     # id_reassignment_suggestions
    List[Dict[str, Any]],     # alternate_field_suggestions
    List[str],                #missing_fields
]:
    """
    Validate and optionally correct imported data for a given table.

    Returns:
    -------
    cleaned_df: pd.DataFrame
    valid_rows: list[dict]
    invalid_rows: list[dict]
    id_reassignment_suggestions: list[dict]
    alternate_field_suggestions: list[dict]
    """
    schema_class = import_registry[table_name]["schema"]

    cleaned_df = df.copy()
    valid_rows: List[dict] = []
    invalid_rows: List[dict] = []
    id_field_reassignment_suggestions: List[Dict[str, Any]] = []
    alternate_field_suggestions: List[Dict[str, Any]] = []

    required_fields = get_required_fields(schema_class)
    missing_fields = [f for f in required_fields if f not in cleaned_df.columns]

    for missing in missing_fields:
        suggested = [
            col for col in cleaned_df.columns if missing.lower() in col.lower()
        ]
        alternate_field_suggestions.append({
            "missing_field": missing,
            "suggested_alternates": suggested
        })
        # Add the column with None so we can still try validation (or override later)
        if missing not in cleaned_df.columns:
            cleaned_df[missing] = None

    id_columns = [
        col
        for col in cleaned_df.columns
        if col.lower().endswith("_id") and col.lower() != "sample_id"
    ]

    for col in id_columns:
        if cleaned_df[col].dropna().empty:
            continue
        first_invalid_example: Optional[str] = None
        for val in cleaned_df[col].dropna():
            if not is_valid_uuid(val):
                first_invalid_example = str(val)
                break
        if first_invalid_example is not None:
            base = col[:-3].lower()
            suggested_name_fields = [
                c for c in cleaned_df.columns if base in c.lower() and "name" in c.lower()
            ]
            id_field_reassignment_suggestions.append({
                "field_name": col,
                "example_value": first_invalid_example,
                "row_index": cleaned_df[cleaned_df[col] == val].index[0],
                "suggested_name_fields": suggested_name_fields,
            })

    for idx, record in cleaned_df.iterrows():
        record_dict = record.to_dict()

        # Debug output for developers inspecting row-by-row validation
        print(f"\nValidating row {idx}:")
        for k, v in record_dict.items():
            print(f"    {k}: {v} ({type(v).__name__})")

        for col in id_columns:
            val = record_dict.get(col, None)
            if auto_generate_uuids and (val is None or not is_valid_uuid(val)):
                new_uuid = uuid.uuid4()
                print(f"[AUTO UUID PATCH] Replacing '{col}' value: {val} -> {new_uuid}")
                record_dict[col] = new_uuid
            else:
                record_dict[col] = parse_uuid(val)

        try:
            validated = schema_class(**record_dict)
            output_dict = validated.dict()
            for col in id_columns:
                output_dict[col] = stringify_uuid(output_dict.get(col))
            valid_rows.append(output_dict)
            for k in cleaned_df.columns:
                cleaned_df.at[idx, k] = output_dict.get(k, None)
        except ValidationError as ve:
            print(f"ValidationError on row {idx}: {ve}")
            if not skip_invalid:
                invalid_rows.append(record_dict)
        except Exception as e:
            print(f"Unexpected error on row {idx}: {type(e).__name__} -> {e}")
            raise

    return cleaned_df, valid_rows, invalid_rows, id_field_reassignment_suggestions, alternate_field_suggestions, missing_fields



def resolve_type(typ):
    if hasattr(typ, '__origin__') and typ.__origin__ is Union:
        args = [arg for arg in get_args(typ) if arg is not type(None)]
        return args[0] if args else str
    return typ

def get_required_fields(schema_class):
    return [
        name for name, model_field in schema_class.model_fields.items()
        if model_field.is_required()
    ]
