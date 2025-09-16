"""Utility for serializing UUID columns before rendering in Streamlit.

Purpose:
    Ensure pandas DataFrames returned to the UI contain string columns so
    Streamlit widgets can display UUID values without serialization errors.

Usage:
    from dashboard_streamlit.utils.convert_uuid import convert_uuid
    cleaned_df = convert_uuid(raw_df)

Key Sections:
    - convert_uuid: scans object columns for UUID instances and casts them.
"""
import uuid
import pandas as pd

def convert_uuid(df: pd.DataFrame) -> pd.DataFrame:
    for col in df.columns:
        if df[col].dtype == "object" and any(isinstance(val, uuid.UUID) for val in df[col].dropna()):
            df[col] = df[col].astype(str)
    return df

