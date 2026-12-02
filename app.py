
import streamlit as st

from pages.login import show_login_page
from pages.register import show_register_page
from pages.dashboard import show_dashboard
from pages.create_project import show_create_project_page
from pages.discovery import show_discovery_page
from pages.documents import show_documents_page
from services.auth_service import logout_user


st.set_page_config(
    page_title="SpecPilot AI",
    page_icon="🚀",
    layout="wide"
)

st.title("🚀 SpecPilot AI")
st.caption("AI-powered requirements discovery and documentation")

if "user" not in st.session_state:
    st.session_state["user"] = None


# Logged-in user
if st.session_state["user"]:

    user = st.session_state["user"]
    user_id = user.id

    st.sidebar.success(f"Logged in: {user.email}")

    selected_page = st.sidebar.radio(
        "Navigation",
        ["Dashboard", "Create Project", "Discovery", "Documents"]
    )

    if st.sidebar.button("Logout"):
        try:
            logout_user()
            st.session_state.clear()
            st.rerun()
        except Exception as e:
            st.error(f"Logout failed: {e}")

    if selected_page == "Dashboard":
        show_dashboard(user_id)

    elif selected_page == "Create Project":
        show_create_project_page(user_id)

    elif selected_page == "Discovery":
        show_discovery_page(user_id)

    elif selected_page == "Documents":
        show_documents_page(user_id)


# Logged-out user
else:

    selected_page = st.radio(
        "Choose an option",
        ["Login", "Register"],
        horizontal=True
    )

    if selected_page == "Login":
        show_login_page()
    else:
        show_register_page()
