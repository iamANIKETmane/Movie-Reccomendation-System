"""Thin HTTP client for the Streamlit dashboard to talk to FastAPI.

Purpose:
    Centralize API interactions so UI code can call descriptive helpers
    rather than handcrafting requests.Session logic.

Usage:
    from dashboard_streamlit import api_client
    samples = api_client.fetch_table('samples')

Key Sections:
    - api_get: generic GET wrapper that surfaces JSON results.
    - import_table_via_api: bulk upload helper using the import registry.
    - post_object_via_api: single-record validator and POST utility.
"""
import requests
import math
import pandas as pd
import streamlit as st
from app.settings import settings
from app.import_registry import import_registry
from pydantic import ValidationError
import json

API_BASE = settings.API_BASE

# GET request to the API
def api_get(path: str, params: dict = {}) -> dict | None:
    """
    Generic GET request to any path under the API base.
    Example: api_get("/samples/distinct/project_name")
    """
    try:
        response = requests.get(f"{API_BASE}{path}", params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"API GET failed for {path}: {e}")
        return None


#IMPORT - POST many records
def import_table_via_api(table_name: str, data: list[dict]) -> dict:
    """Submit a bulk import and surface partial failures in the response."""

    if table_name not in import_registry:
        return {"success": False, "error": f"Unsupported table '{table_name}'"}

    print(f"Uploading {len(data)} records to {API_BASE}/api/import/{table_name}")
    if data:
        print(json.dumps(data[0], indent=2))

    try:
        response = requests.post(f"{API_BASE}/api/import/{table_name}", json=data, timeout=60)
        response.raise_for_status()

        payload = response.json()
        results = payload.get("results", []) if isinstance(payload, dict) else []

        if isinstance(results, list):
            failures = [row for row in results if row.get("status") != "imported"]
            success_count = sum(1 for row in results if row.get("status") == "imported")
            failure_count = len(failures)

            if failures:
                return {
                    "success": False,
                    "error": failures,
                    "response": payload,
                    "success_count": success_count,
                    "failure_count": failure_count,
                }

            return {
                "success": True,
                "response": payload,
                "success_count": success_count,
                "failure_count": 0,
            }

        return {"success": True, "response": payload}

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

    This function validates the input data against the Pydantic schema
    associated with `table_name` and then issues a POST request to
    create a new record.  Due to inconsistent path naming in the
    backend, most tables are created via their pluralised root path
    (e.g., `/projects`), while some special endpoints (like the
    bulk import) are under `/api/`.

    To accommodate this, the helper constructs the correct endpoint
    dynamically:

      * For tables registered in `import_registry`, the default
        assumption is to post to `/{table_name}`.
      * If the backend defines a different path for a given table,
        that special case should be added here.

    Returns a dict with `success` indicating HTTP success and either
    `response` or `error` keys.
    """
    if table_name not in import_registry:
        return {"success": False, "error": f"Unsupported table '{table_name}'"}

    schema = import_registry[table_name]["schema"]

    # Validate floats for NaN/inf values before hitting the API
    for k, v in data.items():
        if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
            return {"success": False, "error": f"Invalid float in column '{k}': {v}"}

    # Schema validation
    try:
        validated = schema(**data)
    except ValidationError as e:
        return {"success": False, "error": f"Validation failed:\n{e}"}

    # Determine endpoint for the POST.  Most resources live at the
    # root-level plural path (e.g. `/projects`).  Special-case any
    # tables that require different prefixes here.
    if table_name == "documents":
        endpoint = f"/documents"
    else:
        endpoint = f"/{table_name}"

    try:
        response = requests.post(f"{API_BASE}{endpoint}", json=validated.dict(), timeout=15)
        response.raise_for_status()
        return {"success": True, "response": response.json()}
    except requests.HTTPError as e:
        try:
            return {"success": False, "error": e.response.json()}
        except Exception:
            return {"success": False, "error": e.response.text}
    except requests.RequestException as e:
        return {"success": False, "error": str(e)}

#Fetch - GET all
def fetch_table(table_name: str) -> pd.DataFrame:
    """
    Fetches all rows from the specified table using the FastAPI route /api/table/{table_name}.
    Returns a pandas DataFrame or an empty DataFrame on failure.
    """
    try:
        response = requests.get(f"{API_BASE}/{table_name}", timeout=10)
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
        response = requests.get(f"{API_BASE}/api/{table_name}/{object_id}", timeout=10)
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
        response = requests.put(f"{API_BASE}/api/{table_name}/{object_id}", json=updated_data, timeout=15)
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
        response = requests.delete(f"{API_BASE}/api/{table_name}/{object_id}", timeout=10)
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
        response = requests.get(f"{API_BASE}/api/{table_name}", params=params, timeout=10)
        response.raise_for_status()
        return {"success": True, "response": response.json()}
    except requests.HTTPError as e:
        try:
            return {"success": False, "error": e.response.json()}
        except Exception:
            return {"success": False, "error": e.response.text}
    except requests.RequestException as e:
        return {"success": False, "error": str(e)}

