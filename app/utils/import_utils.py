import pandas as pd
import difflib
import logging
import requests
from io import BytesIO
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Type, Tuple, List, Dict
from urllib.parse import urlparse
from utils.import_utils import load_file  #
import chardet
from io import IOBase

from app.models import samples, projects, locations, users, scores, shipments

logger = logging.getLogger(__name__)
#TODO change to reflect other automation changes
table_models = {
    "samples": samples.Sample,
    "projects": projects.Project,
    "locations": locations.Location,
    "users": users.User,
    "scores": scores.Score,
    "shipments": shipments.Shipment,
}


def is_url(source) -> bool:
    return isinstance(source, str) and urlparse(source).scheme in ["http", "https"]

def load_file(source) -> pd.DataFrame:
    def try_read_csv(data: bytes) -> pd.DataFrame:
        # Attempt to detect encoding
        result = chardet.detect(data)
        encoding = result["encoding"] or "utf-8"
        try:
            return pd.read_csv(BytesIO(data), encoding=encoding)
        except UnicodeDecodeError:
            return pd.read_csv(BytesIO(data), encoding="latin1")

    if isinstance(source, IOBase):  # Streamlit uploaded file
        ext = source.name.lower()
        data = source.read()
        source.seek(0)  # reset stream
        if ext.endswith(".csv"):
            return try_read_csv(data)
        elif ext.endswith(".xlsx"):
            return pd.read_excel(source)
        else:
            raise ValueError("Unsupported file type. Use CSV or XLSX.")
    
    elif is_url(source):  # Remote file
        resp = requests.get(source)
        resp.raise_for_status()
        content = resp.content
        if source.endswith(".csv"):
            return try_read_csv(content)
        elif source.endswith(".xlsx"):
            return pd.read_excel(BytesIO(content))
        else:
            raise ValueError("Unsupported remote file type. Use CSV or XLSX.")
    
    else:
        raise ValueError("Unsupported file source.")