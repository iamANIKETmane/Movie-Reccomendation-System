import requests
import os
import math

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")  # fallback for safety

def import_samples_via_api(samples_data: list[dict]) -> dict:
    # Debug pass: check for invalid floats
    for row in samples_data:
        for k, v in row.items():
            if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
                return {
                    "success": False,
                    "error": f"Invalid float in column '{k}': {v} (row={row})"
                }
    try:
        response = requests.post(
            f"{API_BASE}/samples/import",  # Make sure this is the correct endpoint
            json={"samples": samples_data}  # ✅ Pass the list of dicts directly
        )
        response.raise_for_status()
        return {"success": True, "response": response.json()}
    except requests.RequestException as e:
        return {"success": False, "error": str(e)}