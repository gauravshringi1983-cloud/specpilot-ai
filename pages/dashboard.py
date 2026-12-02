
import streamlit as st

from services.database_service import (
    get_user_projects,
    get_user_documents,
    update_project,
    delete_project
)


def show_dashboard(user_id):

    st.title("Dashboard")
    st.write("Overview of your software development projects.")

    industries = [
        "Healthcare",
        "Education",
        "E-commerce",
        "Finance",
        "Real Estate",
        "Other"
    ]

    try:
        projects = get_user_projects(user_id)
        documents = get_user_documents(user_id)

        # Dashboard Statistics
        total_projects = len(projects)
        total_documents = len(documents)

        industry_counts = {}

        for project in projects:
            industry = project["industry"]
            industry_counts[industry] = (
                industry_counts.get(industry, 0) + 1
            )

        st.subheader("Project Statistics")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Projects", total_projects)
        col2.metric("Documents Generated", total_documents)
        col3.metric(
            "Industries",
            len(industry_counts)
        )

        st.divider()

        # Industry Breakdown
        st.subheader("Projects by Industry")

        if industry_counts:

            for industry, count in industry_counts.items():

                st.write(f"**{industry}:** {count}")

        else:
            st.info("No industry data available.")

        st.divider()

        # Recent Project Activity
        st.subheader("Recent Projects")

        if not projects:
            st.info("No projects yet. Create your first project!")
            return

        for project in projects:

            project_id = project["id"]

            with st.container(border=True):

                st.subheader(project["project_name"])
                st.write("Industry:", project["industry"])
                st.write("Description:", project["description"])
                st.caption(f"Created: {project['created_at']}")

                with st.expander("Edit Project"):

                    with st.form(f"edit_project_{project_id}"):

                        new_name = st.text_input(
                            "Project Name",
                            value=project["project_name"]
                        )

                        current_industry = project["industry"]

                        industry_index = (
                            industries.index(current_industry)
                            if current_industry in industries
                            else industries.index("Other")
                        )

                        new_industry = st.selectbox(
                            "Industry",
                            industries,
                            index=industry_index
                        )

                        new_description = st.text_area(
                            "Project Description",
                            value=project["description"],
                            height=150
                        )

                        update_submitted = st.form_submit_button(
                            "Save Changes"
                        )

                        if update_submitted:

                            if not new_name.strip() or not new_description.strip():

                                st.warning(
                                    "Project name and description are required."
                                )

                            else:

                                update_project(
                                    user_id,
                                    project_id,
                                    new_name.strip(),
                                    new_industry,
                                    new_description.strip()
                                )

                                st.success("Project updated successfully!")
                                st.rerun()

                with st.expander("Delete Project"):

                    st.warning(
                        "Deleting this project will permanently delete "
                        "its discovery results and saved documents."
                    )

                    confirmation = st.checkbox(
                        "I understand and want to delete this project.",
                        key=f"confirm_delete_{project_id}"
                    )

                    if st.button(
                        "Delete Project",
                        key=f"delete_project_{project_id}",
                        disabled=not confirmation
                    ):

                        delete_project(user_id, project_id)

                        st.success("Project deleted successfully!")
                        st.rerun()

        # Recent Document Activity
        st.divider()
        st.subheader("Recent Document Activity")

        if documents:

            for document in documents[:5]:

                st.write(
                    f"**{document['document_type']}**"
                )
                st.caption(
                    f"Created: {document['created_at']}"
                )

        else:
            st.info("No documents generated yet.")

    except Exception as e:
        st.error(f"Could not load dashboard: {e}")


if __name__ == "__main__":

    if st.session_state.get("user"):
        user_id = st.session_state["user"].id
        show_dashboard(user_id)

    else:
        st.warning("Please log in first.")
