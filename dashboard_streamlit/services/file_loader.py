from io import BytesIO, IOBase
import pandas as pd
import chardet
import requests
from urllib.parse import urlparse

def is_url(source) -> bool:
    return isinstance(source, str) and urlparse(source).scheme in ["http", "https"]

def load_file(source) -> pd.DataFrame:
    def try_read_csv(data: bytes) -> pd.DataFrame:
        result = chardet.detect(data)
        encoding = result["encoding"] or "utf-8"
        try:
            return pd.read_csv(BytesIO(data), encoding=encoding)
        except UnicodeDecodeError:
            return pd.read_csv(BytesIO(data), encoding="latin1")

    if isinstance(source, IOBase):
        ext = source.name.lower()
        data = source.read()
        source.seek(0)
        if ext.endswith(".csv"):
            return try_read_csv(BytesIO(data))
        elif ext.endswith(".xlsx"):
            return pd.read_excel(BytesIO(data))
        else:
            raise ValueError("Unsupported file type. Use CSV or XLSX.")

    elif is_url(source):
        resp = requests.get(source)
        resp.raise_for_status()
        content = resp.content
        if source.endswith(".csv"):
            return try_read_csv(content)
        elif source.endswith(".xlsx"):
            return pd.read_excel(BytesIO(content))
        else:
            raise ValueError("Unsupported remote file type.")

    else:
        raise ValueError("Unsupported file source.")
