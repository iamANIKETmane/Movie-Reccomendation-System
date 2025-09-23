"""Helper script for launching the Streamlit dashboard alongside the API.

Purpose:
    Provide a single entry point for running the Streamlit interface and
    ensure the FastAPI backend is up when local developers open the UI.

Usage:
    python run_dashboard.py
    Requires the `streamlit` CLI and `uvicorn` to be available (typically via
    the project's virtual environment).

Key Sections:
    - ensure_api_running(): checks the configured API_BASE and spawns uvicorn
      when no server is listening yet.
    - launch_streamlit(): delegates to ``streamlit run`` for the UI.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

import requests


API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")
AUTOSTART_ENV = os.getenv("RUN_DASHBOARD_AUTOSTART_API", "")
STREAMLIT_ENTRYPOINT = Path("dashboard_streamlit") / "main.py"


def _normalize_base_url(base_url: str) -> str:
    return base_url.rstrip("/") or base_url



def is_api_running(base_url: str, timeout: float = 1.0) -> bool:
    """Return True when an HTTP request reaches the FastAPI server."""

    try:
        response = requests.get(_normalize_base_url(base_url), timeout=timeout)
        return response.status_code < 500
    except requests.RequestException:
        return False


def start_api_subprocess(host: str, port: int) -> subprocess.Popen:
    """Launch the FastAPI app with uvicorn in a background process."""

    uvicorn_cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "app.main:app",
        "--host",
        host,
        "--port",
        str(port),
        "--reload",
    ]

    return subprocess.Popen(uvicorn_cmd)


def ensure_api_running(base_url: str) -> Optional[subprocess.Popen]:
    """Start the API server if nothing is listening at ``base_url``."""

    if is_api_running(base_url):
        print(f"FastAPI already responding at {base_url}")
        return None

    parsed = urlparse(base_url)
    host = parsed.hostname or "127.0.0.1"
    port = parsed.port or (443 if parsed.scheme == "https" else 80)

    print(f"Starting FastAPI with uvicorn on {host}:{port}...")
    process = start_api_subprocess(host, port)

    deadline = time.time() + 30
    while time.time() < deadline:
        if is_api_running(base_url):
            print("FastAPI is up.")
            return process
        if process.poll() is not None:
            raise RuntimeError("uvicorn process exited unexpectedly")
        time.sleep(1)

    raise TimeoutError("Timed out waiting for FastAPI to start")


def launch_streamlit(app_path: Path, extra_args: Optional[list[str]] = None) -> None:
    """Invoke Streamlit for the dashboard entrypoint.

    Uses ``python -m streamlit`` to ensure the correct interpreter/venv is used
    on all platforms (especially Windows), avoiding PATH issues.
    """

    if not app_path.exists():
        raise FileNotFoundError(f"Streamlit entrypoint not found: {app_path}")

    cmd = [sys.executable, "-m", "streamlit", "run", str(app_path)]
    if extra_args:
        cmd.extend(extra_args)
    subprocess.run(cmd, check=False)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Launch the Streamlit dashboard.")
    parser.add_argument(
        "--api-base",
        default=API_BASE,
        help="Base URL for the FastAPI service (default: %(default)s)",
    )
    if AUTOSTART_ENV:
        default_autostart = AUTOSTART_ENV.lower() in {"1", "true", "yes"}
    else:
        default_autostart = True

    parser.add_argument(
        "--autostart-api",
        dest="autostart_api",
        action="store_true",
        help="Automatically start a uvicorn process when the API is unreachable.",
    )
    parser.add_argument(
        "--no-autostart-api",
        dest="autostart_api",
        action="store_false",
        help="Do not attempt to start the API; useful if uvicorn runs elsewhere.",
    )
    parser.add_argument(
        "streamlit_args",
        nargs=argparse.REMAINDER,
        help="Additional arguments passed through to `streamlit run`.",
    )
    parser.set_defaults(autostart_api=default_autostart)

    return parser.parse_args()


def main() -> None:
    args = parse_args()
    api_process: Optional[subprocess.Popen] = None
    try:
        if args.autostart_api:
            api_process = ensure_api_running(args.api_base)
        else:
            if is_api_running(args.api_base):
                print(f"FastAPI already responding at {args.api_base}")
            else:
                print(
                    "FastAPI not reachable. Start it separately or rerun with --autostart-api."
                )
                return

        launch_streamlit(STREAMLIT_ENTRYPOINT, args.streamlit_args)
    finally:
        if api_process and api_process.poll() is None:
            print("Stopping FastAPI server...")
            api_process.terminate()
            try:
                api_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                api_process.kill()


if __name__ == "__main__":
    main()
