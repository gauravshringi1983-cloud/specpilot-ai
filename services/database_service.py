import streamlit as st
from supabase import create_client, Client
from datetime import datetime, timezone


@st.cache_resource

def get_supabase_client() -> Client:
    """Create and return a Supabase client for the current user session."""

    if "supabase_client" not in st.session_state:

        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_KEY"]

        st.session_state["supabase_client"] = create_client(
            url,
            key
        )

    return st.session_state["supabase_client"]



def create_project(user_id, project_name, industry, description):
    """Save a project for the logged-in user."""

    supabase = get_supabase_client()

    project_data = {
        "user_id": user_id,
        "project_name": project_name,
        "industry": industry,
        "description": description
    }

    response = (
        supabase.table("projects")
        .insert(project_data)
        .execute()
    )

    return response


def get_user_projects(user_id):
    """Retrieve projects belonging to the logged-in user."""

    supabase = get_supabase_client()

    response = (
        supabase.table("projects")
        .select("*")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .execute()
    )

    return response.data


def save_project_document(user_id, project_id, document_type, document_content):
    """Save a generated document to Supabase."""

    supabase = get_supabase_client()

    document_data = {
        "user_id": user_id,
        "project_id": project_id,
        "document_type": document_type,
        "document_content": document_content
    }

    response = (
        supabase.table("project_documents")
        .insert(document_data)
        .execute()
    )

    return response.data


def get_project_documents(user_id, project_id):
    """Retrieve saved documents for a project."""

    supabase = get_supabase_client()

    response = (
        supabase.table("project_documents")
        .select("*")
        .eq("user_id", user_id)
        .eq("project_id", project_id)
        .order("created_at", desc=True)
        .execute()
    )

    return response.data



def update_project_document(user_id, document_id, document_content):
    """Save the current version before updating a document."""

    supabase = get_supabase_client()

    # Fetch existing document
    existing = (
        supabase.table("project_documents")
        .select("*")
        .eq("id", document_id)
        .eq("user_id", user_id)
        .execute()
    )

    if not existing.data:
        return []

    document = existing.data[0]

    # Find the latest version number
    versions = (
        supabase.table("document_versions")
        .select("version_number")
        .eq("document_id", document_id)
        .order("version_number", desc=True)
        .limit(1)
        .execute()
    )

    latest_version = (
        versions.data[0]["version_number"]
        if versions.data else 0
    )

    # Archive current content
    supabase.table("document_versions").insert({
        "document_id": document_id,
        "project_id": document["project_id"],
        "user_id": user_id,
        "version_number": latest_version + 1,
        "document_content": document["document_content"]
    }).execute()

    # Update document
    response = (
        supabase.table("project_documents")
        .update({
            "document_content": document_content,
            "updated_at": datetime.now(timezone.utc).isoformat()
        })
        .eq("id", document_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response.data

def save_discovery_results(
    user_id,
    project_id,
    analysis_result=None,
    clarification_questions=None,
    client_answers=None,
    consolidated_requirements=None
):
    """Save or update project discovery results."""

    supabase = get_supabase_client()

    discovery_data = {
        "user_id": user_id,
        "project_id": project_id,
        "analysis_result": analysis_result,
        "clarification_questions": clarification_questions,
        "client_answers": client_answers,
        "consolidated_requirements": consolidated_requirements,
        "updated_at": datetime.now(timezone.utc).isoformat()
    }

    response = (
        supabase.table("project_discovery")
        .upsert(discovery_data, on_conflict="project_id")
        .execute()
    )

    return response.data


def get_discovery_results(user_id, project_id):
    """Retrieve discovery results for a project."""

    supabase = get_supabase_client()

    response = (
        supabase.table("project_discovery")
        .select("*")
        .eq("user_id", user_id)
        .eq("project_id", project_id)
        .execute()
    )

    return response.data[0] if response.data else None


def update_discovery_results(user_id, project_id, **updates):
    """Update selected discovery fields."""

    supabase = get_supabase_client()

    updates["updated_at"] = datetime.now(timezone.utc).isoformat()

    response = (
        supabase.table("project_discovery")
        .update(updates)
        .eq("user_id", user_id)
        .eq("project_id", project_id)
        .execute()
    )

    return response.data


def update_project(user_id, project_id, project_name, industry, description):
    """Update an existing project."""

    supabase = get_supabase_client()

    response = (
        supabase.table("projects")
        .update({
            "project_name": project_name,
            "industry": industry,
            "description": description
        })
        .eq("id", project_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response.data


def delete_project(user_id, project_id):
    """Delete a project belonging to the logged-in user."""

    supabase = get_supabase_client()

    response = (
        supabase.table("projects")
        .delete()
        .eq("id", project_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response.data


def get_user_documents(user_id):
    """Retrieve all documents belonging to the logged-in user."""

    supabase = get_supabase_client()

    response = (
        supabase.table("project_documents")
        .select("*")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .execute()
    )

    return response.data


def delete_project_document(user_id, document_id):
    """Delete a specific document belonging to the logged-in user."""

    supabase = get_supabase_client()

    response = (
        supabase.table("project_documents")
        .delete()
        .eq("id", document_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response.data

def get_document_versions(user_id, document_id):
    """Retrieve version history for a document."""

    supabase = get_supabase_client()

    response = (
        supabase.table("document_versions")
        .select("*")
        .eq("user_id", user_id)
        .eq("document_id", document_id)
        .order("version_number", desc=True)
        .execute()
    )

    return response.data