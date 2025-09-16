"""Load CSV/XLSX inputs from uploads or URLs for the Streamlit UI.

Purpose:
    Abstract away encoding challenges and multiple delivery mechanisms when
    users provide data files to the dashboard.

Usage:
    from dashboard_streamlit.services.file_loader import load_file
    df = load_file(uploaded_file)

Key Sections:
    - is_url: quick filter distinguishing URLs from in-memory files.
    - try_read_csv: guesses encodings and parses CSV files resiliently.
    - load_file: orchestrates type detection and dispatch to pandas readers.
"""
from io import BytesIO, IOBase
import pandas as pd
import chardet
import requests
from urllib.parse import urlparse
from typing import Union

def is_url(source: Union[str, IOBase]) -> bool:
    return isinstance(source, str) and urlparse(source).scheme in ["http", "https"]

def try_read_csv(data: bytes) -> pd.DataFrame:
    """
    Try to decode and read a CSV from bytes using chardet and fallback.
    """
    result = chardet.detect(data)
    encoding = result["encoding"] or "utf-8"

    for enc in [encoding, "utf-8", "latin1"]:
        try:
            return pd.read_csv(BytesIO(data), encoding=enc, dtype=str)
        except UnicodeDecodeError:
            continue
    raise ValueError("Unable to decode CSV with common encodings.")

def load_file(source: Union[str, IOBase]) -> pd.DataFrame:
    """
    Load a CSV or XLSX file from a local upload, file-like object, or URL.
    Returns a DataFrame with all columns loaded as string initially.
    """

    if isinstance(source, IOBase):  # Uploaded file via Streamlit
        ext = source.name.lower()
        data = source.read()
        source.seek(0)

        if ext.endswith(".csv"):
            return try_read_csv(data)
        elif ext.endswith(".xlsx"):
            return pd.read_excel(BytesIO(data), dtype=str)
        else:
            raise ValueError("Unsupported file type. Please use CSV or XLSX.")

    elif is_url(source):  # Remote URL
        resp = requests.get(source)
        resp.raise_for_status()
        content = resp.content

        if source.lower().endswith(".csv"):
            return try_read_csv(content)
        elif source.lower().endswith(".xlsx"):
            return pd.read_excel(BytesIO(content), dtype=str)
        else:
            raise ValueError("Unsupported remote file type. Only CSV and XLSX allowed.")

    else:
        raise ValueError("Unsupported file source. Must be upload or URL.")


