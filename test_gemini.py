
import streamlit as st
from services.ai_service import (
    analyze_project,
    generate_clarification_questions
)

st.set_page_config(page_title="SpecPilot AI - Discovery Test")

st.title("SpecPilot AI - Requirements Discovery Test")

project_description = st.text_area(
    "Project Description",
    value="A web application where patients can register, search doctors, book appointments, and receive appointment reminders.",
    height=150
)

if st.button("Generate Clarification Questions"):

    if not project_description.strip():
        st.warning("Please enter a project description.")

    else:
        try:
            with st.spinner("Analyzing project..."):
                analysis = analyze_project(project_description)

            with st.spinner("Generating clarification questions..."):
                questions = generate_clarification_questions(
                    project_description,
                    analysis
                )

            st.success("Clarification questions generated!")

            st.subheader("Initial AI Analysis")
            st.write(analysis)

            st.subheader("Clarification Questions")
            st.json(questions)

        except Exception as e:
            st.error(f"Discovery test failed: {e}")
