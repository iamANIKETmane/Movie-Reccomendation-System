import requests
import os

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")  # fallback for safety

def import_samples_via_api(samples_data: list[dict]) -> dict:
    try:
        response = requests.post(API_BASE, json={"samples": samples_data})
        response.raise_for_status()
        return {"success": True, "response": response.json()}
    except requests.RequestException as e:
        return {"success": False, "error": str(e)}