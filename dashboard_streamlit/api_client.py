import requests
import math
import pandas as pd
import streamlit as st
from app.core.settings import settings
from app.import_registry import import_registry
from pydantic import ValidationError

#API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")  # fallback for safety
API_BASE = settings.API_BASE

#IMPORT - POST many records
def import_table_via_api(table_name: str, data: list[dict]) -> dict:
    """
    Validates and imports data to the specified table using FastAPI import_registry.
    """
    if table_name not in import_registry:
        return {"success": False, "error": f"Unsupported table '{table_name}'"}

    schema_class = import_registry[table_name]["schema"]

    for i, row in enumerate(data):
        for k, v in row.items():
            if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
                return {"success": False, "error": f"Invalid float in column '{k}': {v} (row={row})"}
        try:
            schema_class(**row)
        except ValidationError as e:
            return {"success": False, "error": f"Row {i} failed validation:\n{e}"}

    try:
        response = requests.post(f"{API_BASE}/api/import/{table_name}", json=data)
        response.raise_for_status()
        return {"success": True, "response": response.json()}
    except requests.HTTPError as e:
        try:
            return {"success": False, "error": e.response.json()}
        except Exception:
            return {"success": False, "error": e.response.text}
    except requests.RequestException as e:
        return {"success": False, "error": str(e)}

#POST - POST one record
def post_object_via_api(table_name: str, data: dict) -> dict:
    """
    Generic single-record POST helper for any table using the import registry.
    Validates using the correct schema and posts to /api/{table_name}.
    """
    if table_name not in import_registry:
        return {"success": False, "error": f"Unsupported table '{table_name}'"}

    schema = import_registry[table_name]["schema"]

    # Float validation
    for k, v in data.items():
        if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
            return {"success": False, "error": f"Invalid float in column '{k}': {v}"}

    # Schema validation
    try:
        validated = schema(**data)
    except ValidationError as e:
        return {"success": False, "error": f"Validation failed:\n{e}"}

    # Submit to API
    try:
        response = requests.post(f"{API_BASE}/api/{table_name}", json=validated.dict())
        response.raise_for_status()
        return {"success": True, "response": response.json()}
    except requests.HTTPError as e:
        try:
            return {"success": False, "error": e.response.json()}
        except Exception:
            return {"success": False, "error": e.response.text}
    except requests.RequestException as e:
        return {"success": False, "error": str(e)}

import pandas as pd
import requests
import streamlit as st
from app.core.settings import settings

API_BASE = settings.API_BASE

#Fetch - GET all
def fetch_table(table_name: str) -> pd.DataFrame:
    """
    Fetches all rows from the specified table using the FastAPI route /api/table/{table_name}.
    Returns a pandas DataFrame or an empty DataFrame on failure.
    """
    try:
        response = requests.get(f"{API_BASE}/api/table/{table_name}")
        response.raise_for_status()
        records = response.json()

        if not records:
            return pd.DataFrame()

        return pd.DataFrame(records)
    except requests.HTTPError as e:
        st.error(f"Failed to fetch '{table_name}' (HTTP error): {e}")
    except ValueError as e:
        st.error(f"Failed to decode JSON response from '{table_name}': {e}")
    except Exception as e:
        st.error(f"Unexpected error fetching '{table_name}': {e}")

    return pd.DataFrame()

#GET one by ID
def get_object_by_id(table_name: str, object_id: str | int) -> dict:
    """
    Fetch a single object by ID from /api/{table_name}/{id}
    """
    try:
        response = requests.get(f"{API_BASE}/api/{table_name}/{object_id}")
        response.raise_for_status()
        return {"success": True, "response": response.json()}
    except requests.HTTPError as e:
        try:
            return {"success": False, "error": e.response.json()}
        except Exception:
            return {"success": False, "error": e.response.text}
    except requests.RequestException as e:
        return {"success": False, "error": str(e)}

#PUT/PATCH
def update_object_via_api(table_name: str, object_id: str | int, updated_data: dict) -> dict:
    """
    Update an object using PUT at /api/{table_name}/{id}
    """
    try:
        response = requests.put(f"{API_BASE}/api/{table_name}/{object_id}", json=updated_data)
        response.raise_for_status()
        return {"success": True, "response": response.json()}
    except requests.HTTPError as e:
        try:
            return {"success": False, "error": e.response.json()}
        except Exception:
            return {"success": False, "error": e.response.text}
    except requests.RequestException as e:
        return {"success": False, "error": str(e)}

#DELETE object by ID
def delete_object_via_api(table_name: str, object_id: str | int) -> dict:
    """
    Delete an object from /api/{table_name}/{id}
    """
    try:
        response = requests.delete(f"{API_BASE}/api/{table_name}/{object_id}")
        response.raise_for_status()
        return {"success": True}
    except requests.HTTPError as e:
        try:
            return {"success": False, "error": e.response.json()}
        except Exception:
            return {"success": False, "error": e.response.text}
    except requests.RequestException as e:
        return {"success": False, "error": str(e)}

# GET paginated/filtered
def list_table_paginated(table_name: str, params: dict = {}) -> dict:
    """
    List rows from /api/{table_name} with optional query parameters for filtering, sorting, or pagination.
    Example: params = {"project_id": "XYZ", "limit": 50, "offset": 100}
    """
    try:
        response = requests.get(f"{API_BASE}/api/{table_name}", params=params)
        response.raise_for_status()
        return {"success": True, "response": response.json()}
    except requests.HTTPError as e:
        try:
            return {"success": False, "error": e.response.json()}
        except Exception:
            return {"success": False, "error": e.response.text}
    except requests.RequestException as e:
        return {"success": False, "error": str(e)}
