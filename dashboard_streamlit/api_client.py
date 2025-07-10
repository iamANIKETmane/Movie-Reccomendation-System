import requests
import os
import math

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")  # fallback for safety

def import_table_via_api(table_name: str, data: list[dict]) -> dict:
    """
    Imports a list of dicts to the specified table using the dynamic import API.
    Performs float checks before submitting.
    """

    # Debug pass: check for invalid floats
    for row in data:
        for k, v in row.items():
            if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
                return {
                    "success": False,
                    "error": f"Invalid float in column '{k}': {v} (row={row})"
                }

    try:
        response = requests.post(
            f"{API_BASE}/api/import/{table_name}",
            json=data  # raw list of records
        )
        response.raise_for_status()
        return {"success": True, "response": response.json()}
    except requests.HTTPError as e:
        try:
            error_msg = response.json()
        except Exception:
            error_msg = str(e)
        return {"success": False, "error": error_msg}
    except requests.RequestException as e:
        return {"success": False, "error": str(e)}
