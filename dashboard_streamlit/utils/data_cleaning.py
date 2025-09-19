"""Data wrangling helpers used by the dashboard import workflow.

Purpose:
    Normalize uploaded tabular data so it can be validated and ingested by
    the backend APIs without manual intervention.

Usage:
    from dashboard_streamlit.utils import data_cleaning
    normalized = data_cleaning.standardize_column_types(raw_df)

Key Sections:
    - standardize_column_types: infers consistent numeric/text types.
    - remove_json_incompatible: drops values Arrow/JSON cannot serialize.
    - fill_in_missing_columns: ensures schema-mandated fields exist.
"""
import pandas as pd
import math
from collections import Counter, OrderedDict
from datetime import datetime
from typing import Dict, List, Tuple, Type
from typing import get_args, get_origin
import pyarrow as pa
from difflib import get_close_matches
import numpy as np
from app.import_registry import import_registry
from pydantic_core import PydanticUndefined as Undefined

def standardize_column_types(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()
    for col in cleaned.columns:
        # Try parsing as float
        coerced = pd.to_numeric(cleaned[col], errors="coerce")
        num_valid = coerced.notna().sum()
        total = cleaned[col].notna().sum()

        # Only use numeric if it seems dominant
        if total > 0 and num_valid / total > 0.6:
            # Cap to float64 range
            coerced = coerced.apply(lambda x: x if pd.isna(x) or (np.finfo(np.float64).min < x < np.finfo(np.float64).max) else None)
            cleaned[col] = coerced
            continue

        # Otherwise fallback to most common type
        type_counts = Counter(type(val) for val in cleaned[col] if pd.notna(val))
        if len(type_counts) > 1:
            most_common_type, _ = type_counts.most_common(1)[0]
            try:
                cleaned[col] = cleaned[col].apply(
                    lambda x: x if isinstance(x, most_common_type) or pd.isna(x) else most_common_type(x)
                )
            except Exception:
                cleaned[col] = cleaned[col].apply(
                    lambda x: x if isinstance(x, most_common_type) or pd.isna(x) else None
                )

    return cleaned

def remove_json_incompatible(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()
    for col in cleaned.columns:
        try:
            # Try converting the column to a pyarrow array (stricter than json)
            pa.array(cleaned[col].dropna().tolist())
        except Exception as e:
            # Replace entire column with None
            cleaned[col] = None
    return cleaned

def match_columns(user_df: pd.DataFrame, target_columns: List[str]) -> Tuple[Dict[str, str], List[str]]:
    corrected = {}
    unmatched = []

    for col in user_df.columns:
        matches = get_close_matches(col, target_columns, n=1, cutoff=0.6)
        if matches:
            corrected[col] = matches[0]
        else:
            unmatched.append(col)

    return corrected, unmatched

def review_matches(corrected: Dict[str, str], session_state: Dict[str, str]) -> Tuple[Dict[str, str], List[str]]:
    
    """
    Processes user decisions for each fuzzy match.

    Args:
        corrected: suggested mappings (user_col -> target_col)
        session_state: user decisions (user_col -> "Accept" or "Reject")

    Returns:
        final_matches: accepted mappings
        rejected: list of user columns rejected
    """
    
    final_matches = {}
    rejected = []

    for k, v in corrected.items():
        decision = session_state.get(f"fuzzy_{k}", "")
        if decision == "Accept":
            final_matches[k] = v
        elif decision == "Reject":
            rejected.append(k)
        else:
            rejected.append(k)

    return final_matches, rejected

def manual_matching(
    unmatched: List[str],
    target_columns: List[str],
    session_state: Dict[str, str]
) -> Tuple[Dict[str, str], List[str], List[str]]:
    manual_matches = {}
    unresolved = []
    skipped = []

    for col in unmatched:
        selection = session_state.get(f"manual_{col}", "")
        if selection == "none":
            skipped.append(col)
        elif selection:
            manual_matches[col] = selection
        else:
            unresolved.append(col)

    return manual_matches, unresolved, skipped

def apply_final_column_mapping(df: pd.DataFrame, final_matches: Dict[str, str]) -> pd.DataFrame:
    """Collapse uploaded columns into their canonical schema counterparts.

    Each entry in ``final_matches`` maps an uploaded column name to a target
    column in the samples schema.  When multiple uploaded columns resolve to
    the same target (for example, "project" and "project_name" both mapped to
    ``project_name``), their data is merged so the canonical column contains the
    union of non-null values without creating duplicate headers.
    """

    target_to_sources: "OrderedDict[str, List[str]]" = OrderedDict()
    for original_column in df.columns:
        if original_column in final_matches:
            target = final_matches[original_column]
            target_to_sources.setdefault(target, []).append(original_column)

    # Ensure every target appears even if it did not originate from the file
    for target in final_matches.values():
        target_to_sources.setdefault(target, [])

    result = pd.DataFrame(index=df.index)

    for target, sources in target_to_sources.items():
        if not sources:
            # Create an empty column so downstream filling logic can populate it.
            result[target] = pd.Series([None] * len(df), index=df.index)
            continue

        combined = df[sources[0]].copy()
        for src in sources[1:]:
            combined = combined.combine_first(df[src])
        result[target] = combined

    return result

def clean_and_prepare_for_preview(df: pd.DataFrame) -> pd.DataFrame:
    df = df.replace([np.inf, -np.inf], np.nan).infer_objects(copy=False)
    df = df.where(pd.notnull(df), None)
    df = df.map(clean_nan_inf)

    return df



def _resolve_annotation(annotation):
    origin = get_origin(annotation)
    if origin is None:
        return annotation
    if origin is list:
        return annotation
    args = [arg for arg in get_args(annotation) if arg is not type(None)]
    return args[0] if args else annotation


def _coerce_to_string(series: pd.Series) -> pd.Series:
    return series.apply(lambda value: None if pd.isna(value) else str(value))


def _coerce_to_datetime_iso(series: pd.Series) -> pd.Series:
    if series.empty:
        return series

    converted = pd.to_datetime(series, errors="coerce", utc=False)

    if converted.isna().all() and pd.api.types.is_numeric_dtype(series):
        converted = pd.to_datetime(series, errors="coerce", unit="s", utc=True)

    def to_iso(ts):
        if pd.isna(ts):
            return None
        if isinstance(ts, pd.Timestamp):
            return ts.isoformat()
        if isinstance(ts, datetime):
            return ts.isoformat()
        return str(ts)

    return converted.apply(to_iso)


def ensure_schema_types(df: pd.DataFrame, schema_class: Type) -> pd.DataFrame:
    """Align DataFrame column types with the schema expectations."""

    adjusted = df.copy()

    for field_name, field_info in schema_class.model_fields.items():
        if field_name not in adjusted.columns:
            continue

        base_type = _resolve_annotation(field_info.annotation)
        series = adjusted[field_name]

        if base_type is str:
            adjusted[field_name] = _coerce_to_string(series)
        elif base_type is datetime:
            adjusted[field_name] = _coerce_to_datetime_iso(series)

    return adjusted

def fill_in_missing_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Ensure that the DataFrame contains all fields defined in the samples
    schema.  If a field is missing and has a default factory, that factory
    will be invoked once and the value will be used for every row.  For
    optional fields with no default, a column of None values will be added.

    Previously this function contained a stray `breakpoint()` call, which
    halted execution during imports.  That has been removed and the
    function now operates without interrupting the user experience.
    """
    # Get all fields from the sample schema
    schema = import_registry["samples"]["schema"]

    for field_name, field_info in schema.model_fields.items():
        if field_name not in df.columns:
            if field_info.default_factory is not None:
                # Use the same default for all rows
                default_value = field_info.default_factory()
                df[field_name] = [default_value] * len(df)
            else:
                # Fallback for optional fields with no default
                df[field_name] = None
    return df

def check_arrow_compatibility(col_data: pd.Series) -> None:
    try:
        pa.array(col_data)
    except Exception as e:
        raise RuntimeError(f"Column '{col_data.name}' failed Arrow compatibility: {e}") from e

def clean_nan_inf(val):
    if isinstance(val, float) and (math.isnan(val) or math.isinf(val)):
        return None
    return val

