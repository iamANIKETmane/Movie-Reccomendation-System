from dashboard_streamlit.ui import landing, view_samples


if "user" not in st.session_state:
    landing.render()
    st.warning("🔐 Please log in to access the dashboard.")
    st.stop()
else:
    st.set_page_config(page_title="Sample Dashboard", layout="wide")
    st.title("Sample Tracking Dashboard")
    st.write(f"✅ Logged in as **{st.session_state['user']['email']}**")

    view_samples.render()
