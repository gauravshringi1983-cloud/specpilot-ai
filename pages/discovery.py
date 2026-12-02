
import streamlit as st

from services.database_service import (
    get_user_projects,
    get_discovery_results,
    save_discovery_results
)

from services.ai_service import (
    analyze_project,
    generate_clarification_questions,
    consolidate_requirements
)


def show_discovery_page(user_id):

    st.title("AI Requirements Discovery")
    st.write("Analyze your project and discover missing requirements.")

    try:
        projects = get_user_projects(user_id)

        if not projects:
            st.info("No projects found. Please create a project first.")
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

        # Load saved discovery results
        saved_results = get_discovery_results(user_id, project_id)

        if saved_results:

            st.session_state["analysis_result"] = (
                saved_results.get("analysis_result")
            )
            st.session_state["analysis_project_id"] = project_id

            st.session_state["clarification_result"] = (
                saved_results.get("clarification_questions")
            )
            st.session_state["clarification_project_id"] = project_id

            st.session_state["client_answers"] = (
                saved_results.get("client_answers")
            )

            st.session_state["consolidated_requirements"] = (
                saved_results.get("consolidated_requirements")
            )
            st.session_state["consolidated_project_id"] = project_id

        else:
            for key in [
                "analysis_result",
                "analysis_project_id",
                "clarification_result",
                "clarification_project_id",
                "client_answers",
                "consolidated_requirements",
                "consolidated_project_id"
            ]:
                st.session_state.pop(key, None)

        st.subheader("Project Description")
        st.write(selected_project["description"])

        # Step 1: AI Analysis
        if st.button("Start AI Analysis"):

            with st.spinner("Gemini is analyzing your project..."):

                analysis = analyze_project(
                    selected_project["description"]
                )

                st.session_state["analysis_result"] = analysis
                st.session_state["analysis_project_id"] = project_id

                st.session_state.pop("clarification_result", None)
                st.session_state.pop("clarification_project_id", None)
                st.session_state.pop("client_answers", None)
                st.session_state.pop("consolidated_requirements", None)
                st.session_state.pop("consolidated_project_id", None)

                save_discovery_results(
                    user_id,
                    project_id,
                    analysis_result=analysis,
                    clarification_questions=None,
                    client_answers=None,
                    consolidated_requirements=None
                )

            st.success("Analysis saved successfully!")

        if st.session_state.get("analysis_project_id") == project_id:

            st.success("Project analysis completed!")

            st.subheader("AI Analysis Results")
            st.write(st.session_state["analysis_result"])

            # Step 2: Generate Clarification Questions
            if st.button("Generate Clarification Questions"):

                with st.spinner("Generating clarification questions..."):

                    questions = generate_clarification_questions(
                        selected_project["description"],
                        st.session_state["analysis_result"]
                    )

                    st.session_state["clarification_result"] = questions
                    st.session_state["clarification_project_id"] = project_id

                    st.session_state.pop("client_answers", None)
                    st.session_state.pop("consolidated_requirements", None)
                    st.session_state.pop("consolidated_project_id", None)

                    save_discovery_results(
                        user_id,
                        project_id,
                        analysis_result=st.session_state["analysis_result"],
                        clarification_questions=questions,
                        client_answers=None,
                        consolidated_requirements=None
                    )

                st.success("Clarification questions saved successfully!")

            if st.session_state.get("clarification_project_id") == project_id:

                questions_data = st.session_state["clarification_result"]

                st.subheader("Clarification Questions")

                answers = {}

                with st.form("client_answers_form"):

                    for category in questions_data["categories"]:

                        st.markdown(f"### {category['category']}")

                        for question in category["questions"]:

                            question_id = question["id"]
                            question_text = question["question"]

                            st.write(f"**{question_id}: {question_text}**")

                            if question["answer_type"] == "choice":

                                answer = st.selectbox(
                                    "Select your answer",
                                    question["options"],
                                    key=f"{project_id}_{question_id}"
                                )

                            else:

                                answer = st.text_area(
                                    "Enter your answer",
                                    key=f"{project_id}_{question_id}"
                                )

                            answers[question_id] = answer

                    submitted = st.form_submit_button("Submit All Answers")

                    if submitted:

                        if any(
                            not str(answer).strip()
                            for answer in answers.values()
                        ):
                            st.warning(
                                "Please answer all questions before submitting."
                            )

                        else:
                            st.session_state["client_answers"] = answers

                            save_discovery_results(
                                user_id,
                                project_id,
                                analysis_result=st.session_state["analysis_result"],
                                clarification_questions=questions_data,
                                client_answers=answers,
                                consolidated_requirements=None
                            )

                            st.success("All answers saved successfully!")

                # Display submitted answers
                if st.session_state.get("client_answers"):

                    st.subheader("Submitted Answers")

                    for question_id, answer in st.session_state["client_answers"].items():
                        st.write(f"**{question_id}:** {answer}")

                    # Step 3: Consolidate Requirements
                    if st.button("Consolidate Requirements"):

                        with st.spinner(
                            "AI is consolidating project requirements..."
                        ):

                            consolidated = consolidate_requirements(
                                selected_project["description"],
                                st.session_state["analysis_result"],
                                st.session_state["client_answers"]
                            )

                            st.session_state["consolidated_requirements"] = consolidated
                            st.session_state["consolidated_project_id"] = project_id

                            save_discovery_results(
                                user_id,
                                project_id,
                                analysis_result=st.session_state["analysis_result"],
                                clarification_questions=questions_data,
                                client_answers=st.session_state["client_answers"],
                                consolidated_requirements=consolidated
                            )

                        st.success("Consolidated requirements saved successfully!")

                    # Display consolidated requirements
                    if st.session_state.get("consolidated_project_id") == project_id:

                        st.subheader("Consolidated Requirements")

                        st.markdown(
                            st.session_state["consolidated_requirements"]
                        )

    except Exception as e:
        st.error(f"Discovery error: {e}")


if __name__ == "__main__":
    if st.session_state.get("user"):
        show_discovery_page(st.session_state["user"].id)
    else:
        st.warning("Please log in first.")
