import requests
import os

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")  # fallback for safety

def import_samples_via_api(samples_data: list[dict]) -> dict:
    try:
        response = requests.post(
            f"{API_BASE}/samples/import",  # Make sure this is the correct endpoint
            json={"samples": samples_data}  # ✅ Pass the list of dicts directly
        )
        response.raise_for_status()
        return {"success": True, "response": response.json()}
    except requests.RequestException as e:
        return {"success": False, "error": str(e)}