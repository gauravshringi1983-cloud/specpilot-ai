
import streamlit as st
from services.auth_service import register_user


def show_register_page():
    st.title("Create Your SpecPilot AI Account")

    with st.form("register_form"):
        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        submitted = st.form_submit_button("Create Account")

        if submitted:
            if not email.strip() or not password:
                st.error("Please fill in all fields.")

            elif password != confirm_password:
                st.error("Passwords do not match.")

            elif len(password) < 8:
                st.error("Password must be at least 8 characters.")

            else:
                try:
                    response = register_user(email.strip(), password)

                    if response.user:
                        if response.session:
                            st.success("Account created successfully!")
                        else:
                            st.success(
                                "Account created! Please check your email "
                                "to confirm your account before logging in."
                            )
                    else:
                        st.error("Registration could not be completed.")

                except Exception as e:
                    st.error(f"Registration failed: {e}")


if __name__ == "__main__":
    show_register_page()
