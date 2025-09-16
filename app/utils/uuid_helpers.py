"""UUID helper functions shared by backend and dashboard layers.

Purpose:
    Normalize UUID parsing, validation, and serialization so that both
    SQLAlchemy models and Streamlit DataFrames can interchange values safely.

Usage:
    from app.utils.uuid_helpers import stringify_uuid, is_valid_uuid

Key Sections:
    - parse_uuid: tolerate None/invalid strings when casting to UUID.
    - stringify_uuid / stringify_uuids_in_df: convert UUID objects to strings.
    - is_valid_uuid: quick predicate for validation routines.
"""
import uuid
from typing import Optional
import pandas as pd

def parse_uuid(val: Optional[str]) -> Optional[uuid.UUID]:
    try:
        return uuid.UUID(str(val)) if val else None
    except Exception:
        return None

# Pandas likes strings, API uses UUID objects. Need to convert
def stringify_uuid(val: Optional[uuid.UUID]) -> Optional[str]:
    return str(val) if isinstance(val, uuid.UUID) else val

def stringify_uuids_in_df(df: pd.DataFrame) -> pd.DataFrame:
    return df.map(stringify_uuid)

def is_valid_uuid(value) -> bool:
    try:
        uuid.UUID(str(value))
        return True
    except (ValueError, TypeError):

        return False
def safe_uuid(val):
    try:
        return uuid.UUID(str(val)) if val else None
    except Exception:
        return None

