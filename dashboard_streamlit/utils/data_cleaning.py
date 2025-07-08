import numpy as np
import pandas as pd
import uuid
import datetime
import streamlit as st

def clean_for_json(df: pd.DataFrame, enable_debug: bool = True) -> pd.DataFrame:
    df = df.copy()  # avoid modifying original DataFrame

    # Replace infinities with NaN
    df.replace([np.inf, -np.inf], np.nan)

    # Go column by column
    for col in df.columns:
        col_data = df[col]
        sample_val = next((x for x in col_data if pd.notnull(x)), None)

        if sample_val is None:
            # If column is entirely null
            if pd.api.types.is_numeric_dtype(col_data):
                df[col] = col_data.fillna(0)
            else:
                df[col] = col_data.fillna("Unknown")
            continue

        # Convert UUIDs and datetime objects to string
        if isinstance(sample_val, (uuid.UUID, datetime.date, datetime.datetime, pd.Timestamp)):
            df[col] = col_data.astype(str)

        # If float but values are all integers, cast to int
        elif pd.api.types.is_float_dtype(col_data):
            if (col_data.dropna() % 1 == 0).all():
                df[col] = col_data.astype("Int64").fillna(0)
            else:
                df[col] = col_data.fillna(0.0)

        # Handle object/string columns
        elif pd.api.types.is_object_dtype(col_data):
            try:
                df[col] = col_data.fillna("Unknown").astype(str)
            except Exception:
                df[col] = col_data.apply(lambda x: str(x) if pd.notnull(x) else "Unknown")

    # Final catch-all: drop any remaining NaNs or non-serializables
    df = df.where(pd.notnull(df), None)

    # Debug preview
    if enable_debug:
        st.subheader("🔍 Cleaned Data Preview")
        st.dataframe(df)
        #st.text("🧼 Null values remaining per column:")
        #st.write(df.isna().sum())

    return df