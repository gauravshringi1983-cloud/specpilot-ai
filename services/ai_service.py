
import streamlit as st
from google import genai
import json

from prompts.analysis_prompt import ANALYSIS_PROMPT
from prompts.clarification_prompt import CLARIFICATION_PROMPT
from prompts.consolidation_prompt import CONSOLIDATION_PROMPT
from prompts.documentation_prompt import DOCUMENTATION_PROMPT


@st.cache_resource
def get_gemini_client():
    """Create and return the Gemini AI client."""

    api_key = st.secrets["GEMINI_API_KEY"]

    client = genai.Client(api_key=api_key)

    return client


def test_gemini_connection():
    """Test whether Gemini is responding."""

    client = get_gemini_client()

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Reply with: SpecPilot AI Gemini connection successful."
    )

    return response.text


def analyze_project(project_description):
    """Analyze a project description using Gemini."""

    client = get_gemini_client()

    prompt = ANALYSIS_PROMPT.format(
        project_description=project_description
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


def generate_clarification_questions(project_description, analysis_result):
    """Generate structured clarification questions using Gemini."""

    client = get_gemini_client()

    prompt = CLARIFICATION_PROMPT.format(
        project_description=project_description,
        analysis_result=analysis_result
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    try:
        return json.loads(response.text)

    except json.JSONDecodeError:
        raise ValueError(
            "Gemini returned an invalid JSON response. Please try again."
        )

def consolidate_requirements(project_description, analysis_result, client_answers):
    """Consolidate project information and client answers using Gemini."""

    client = get_gemini_client()

    prompt = CONSOLIDATION_PROMPT.format(
        project_description=project_description,
        analysis_result=analysis_result,
        client_answers=json.dumps(client_answers, indent=2)
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


def generate_document(document_type, project_name, consolidated_requirements):
    """Generate project documentation using Gemini."""

    client = get_gemini_client()

    prompt = DOCUMENTATION_PROMPT.format(
        document_type=document_type,
        project_name=project_name,
        consolidated_requirements=consolidated_requirements
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


