
import streamlit as st

from services.database_service import (
    get_user_projects,
    save_project_document,
    get_project_documents,
    update_project_document,
    delete_project_document,
    get_document_versions
)

from services.document_service import (
    export_to_docx,
    export_to_pdf
)

from services.ai_service import generate_document


def show_documents_page(user_id):

    st.title("Project Documentation")
    st.write("Generate, edit, save, and manage project documents.")

    try:
        projects = get_user_projects(user_id)

        if not projects:
            st.info("Please create a project first.")
            return

        project_options = {
            project["project_name"]: project
            for project in projects
        }

        selected_project_name = st.selectbox(
            "Select Project",
            list(project_options.keys())
        )

        selected_project = project_options[selected_project_name]
        project_id = selected_project["id"]

        st.divider()

        # Generate a new document
        st.subheader("Generate New Document")

        document_types = [
            "BRD",
            "FRD",
            "User Stories",
            "Acceptance Criteria"
        ]

        selected_document = st.selectbox(
            "Select Document Type",
            document_types
        )

        consolidated = None

        if st.session_state.get("consolidated_project_id") == project_id:
            consolidated = st.session_state.get("consolidated_requirements")

        if consolidated:

            if st.button("Generate Document"):

                with st.spinner(f"Generating {selected_document}..."):

                    generated = generate_document(
                        selected_document,
                        selected_project["project_name"],
                        consolidated
                    )

                    save_project_document(
                        user_id,
                        project_id,
                        selected_document,
                        generated
                    )

                st.success(f"{selected_document} generated and saved!")
                st.rerun()

        else:
            st.info(
                "Complete Requirements Discovery and Consolidation "
                "before generating a new document."
            )

        st.divider()

        # Retrieve saved documents
        st.subheader("Saved Documents")

        saved_documents = get_project_documents(user_id, project_id)

        if not saved_documents:
            st.info("No saved documents found for this project.")
            return

        # Search and filter
        col1, col2 = st.columns(2)

        with col1:
            search_text = st.text_input(
                "Search Documents",
                placeholder="Search by document type or content..."
            )

        with col2:
            filter_type = st.selectbox(
                "Filter by Document Type",
                ["All"] + document_types
            )

        filtered_documents = saved_documents

        if search_text.strip():

            search_lower = search_text.strip().lower()

            filtered_documents = [
                doc for doc in filtered_documents
                if search_lower in doc["document_type"].lower()
                or search_lower in doc["document_content"].lower()
            ]

        if filter_type != "All":

            filtered_documents = [
                doc for doc in filtered_documents
                if doc["document_type"] == filter_type
            ]

        st.caption(
            f"Showing {len(filtered_documents)} of "
            f"{len(saved_documents)} documents"
        )

        if not filtered_documents:
            st.warning("No documents match your search or filter.")
            return

        document_options = {
            (
                f"{doc['document_type']} | "
                f"{doc['updated_at']} | {doc['id'][:8]}"
            ): doc
            for doc in filtered_documents
        }

        selected_saved_label = st.selectbox(
            "Select a document to edit",
            list(document_options.keys())
        )

        selected_saved_document = document_options[selected_saved_label]
        document_id = selected_saved_document["id"]

        st.subheader(
            f"Edit {selected_saved_document['document_type']}"
        )

        editor_key = (
            f"editor_{document_id}_"
            f"{selected_saved_document['updated_at']}"
        )

        edited_content = st.text_area(
            "Document Content",
            value=selected_saved_document["document_content"],
            height=500,
            key=editor_key
        )

        if st.button("Save Changes"):

            if edited_content == selected_saved_document["document_content"]:
                st.info("No changes detected.")

            else:
                update_project_document(
                    user_id,
                    document_id,
                    edited_content
                )

                st.success("Document updated successfully!")
                st.rerun()

        # Version history
        st.divider()
        st.subheader("Document Version History")

        versions = get_document_versions(user_id, document_id)

        if not versions:
            st.info(
                "No previous versions yet. "
                "A version will be saved when you edit this document."
            )

        else:
            st.caption(
                f"{len(versions)} previous version(s) available."
            )

            version_options = {
                (
                    f"Version {version['version_number']} | "
                    f"{version['created_at']}"
                ): version
                for version in versions
            }

            selected_version_label = st.selectbox(
                "Select a previous version",
                list(version_options.keys())
            )

            selected_version = version_options[selected_version_label]

            st.text_area(
                "Previous Version Content",
                value=selected_version["document_content"],
                height=300,
                disabled=True,
                key=f"previous_version_{document_id}_{selected_version['id']}"
            )

            confirm_restore = st.checkbox(
                "I want to restore this previous version.",
                key=f"confirm_restore_{document_id}_{selected_version['id']}"
            )

            if st.button(
                "Restore Selected Version",
                disabled=not confirm_restore
            ):

                update_project_document(
                    user_id,
                    document_id,
                    selected_version["document_content"]
                )

                st.success(
                    "Previous version restored successfully! "
                    "The content replaced by this restoration was archived."
                )

                st.rerun()

        # Delete selected document
        st.divider()
        st.subheader("Delete Document")

        st.warning(
            "Deleting this document is permanent. "
            "Its version history will also be deleted."
        )

        confirm_delete = st.checkbox(
            "I understand and want to permanently delete this document.",
            key=f"confirm_delete_{document_id}"
        )

        if st.button(
            "Delete Selected Document",
            disabled=not confirm_delete
        ):

            delete_project_document(
                user_id,
                document_id
            )

            st.success("Document deleted successfully!")
            st.rerun()

        # Export document
        st.divider()
        st.subheader("Export Document")

        docx_file = export_to_docx(
            selected_project["project_name"],
            selected_saved_document["document_type"],
            edited_content
        )

        pdf_file = export_to_pdf(
            selected_project["project_name"],
            selected_saved_document["document_type"],
            edited_content
        )

        document_type = (
            selected_saved_document["document_type"]
            .replace(" ", "-")
        )

        project_name = (
            selected_project["project_name"]
            .strip()
            .replace(" ", "-")
        )

        file_name = f"{document_type}-{project_name}"

        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                label="Download Word (.docx)",
                data=docx_file,
                file_name=f"{file_name}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )

        with col2:
            st.download_button(
                label="Download PDF",
                data=pdf_file,
                file_name=f"{file_name}.pdf",
                mime="application/pdf"
            )

    except Exception as e:
        st.error(f"Document management error: {e}")


if __name__ == "__main__":

    if st.session_state.get("user"):
        show_documents_page(st.session_state["user"].id)

    else:
        st.warning("Please log in first.")
