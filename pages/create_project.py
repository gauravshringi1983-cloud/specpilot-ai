
import streamlit as st
from services.database_service import create_project


def show_create_project_page(user_id):

    st.title("Create New Project")

    with st.form("create_project_form"):

        project_name = st.text_input("Project Name")

        industry = st.selectbox(
            "Select Industry",
            [
                "Healthcare",
                "Education",
                "E-commerce",
                "Finance",
                "Real Estate",
                "Other"
            ]
        )

        description = st.text_area(
            "Describe your client's project idea",
            height=150
        )

        submitted = st.form_submit_button("Create Project")

        if submitted:

            if not project_name.strip() or not description.strip():
                st.warning("Please enter the project name and description.")

            else:
                try:
                    create_project(
                        user_id=user_id,
                        project_name=project_name.strip(),
                        industry=industry,
                        description=description.strip()
                    )

                    st.success("Project saved successfully!")

                except Exception as e:
                    st.error(f"Could not save project: {e}")
if __name__ == "__main__":
    if st.session_state.get("user"):
        user_id = st.session_state["user"].id
        show_create_project_page(user_id)
    else:
        st.warning("Please log in first.")