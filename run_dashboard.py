# run_dashboard.py
import os
import subprocess

# Point to the actual Streamlit app path
app_path = os.path.join("dashboard_streamlit", "streamlit_app.py")
subprocess.run(["streamlit", "run", app_path])