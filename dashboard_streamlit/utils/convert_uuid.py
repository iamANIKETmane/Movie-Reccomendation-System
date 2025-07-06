import uuid
import pandas as pd

def convert_uuid_columns_to_str(df: pd.DataFrame) -> pd.DataFrame:
    for col in df.columns:
        if df[col].dtype == "object" and any(isinstance(val, uuid.UUID) for val in df[col].dropna()):
            df[col] = df[col].astype(str)
    return df