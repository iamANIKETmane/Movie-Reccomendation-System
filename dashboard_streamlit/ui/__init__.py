"""Expose Streamlit page modules for easy tab assembly.

Purpose:
    Collect the UI page renderers so the main dashboard can import them
    without referencing individual module paths.

Usage:
    from dashboard_streamlit.ui import add_samples, view_samples

Key Sections:
    - Individual page modules: implement Streamlit render() functions.
"""
