
import streamlit as st
from services.auth_service import login_user


def show_login_page():
    st.title("Welcome Back to SpecPilot AI")

    with st.form("login_form"):
        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")

        submitted = st.form_submit_button("Login")

        if submitted:
            if not email.strip() or not password:
                st.error("Please enter your email and password.")

            else:
                try:
                    response = login_user(email.strip(), password)

                    if response.session:
                        st.session_state["user"] = response.user
                        st.session_state["access_token"] = (
                            response.session.access_token
                        )
                        st.rerun()
                    else:
                        st.error("Login failed. Please try again.")

                except Exception as e:
                    st.error(f"Login failed: {e}")


if __name__ == "__main__":
    show_login_page()
