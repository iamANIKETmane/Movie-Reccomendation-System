"""Helper script for launching the Streamlit dashboard locally.

Purpose:
    Provide a single entry point for running the Streamlit interface without
    needing to remember the nested module path.

Usage:
    python run_dashboard.py
    Requires the `streamlit` CLI to be available on PATH and the project
    dependencies installed.

Key Sections:
    - app_path resolution: builds the filesystem path to streamlit_app.py.
    - subprocess.run: delegates to `streamlit run` to start the UI server.
"""

import os
import subprocess

# Point to the actual Streamlit app path within the repository layout.
app_path = os.path.join("dashboard_streamlit", "streamlit_app.py")
subprocess.run(["streamlit", "run", app_path], check=False)
