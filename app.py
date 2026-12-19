
import streamlit as st
import time
from main import research_agent

from memory.database import (
    initialize_database,
    get_research_history,
    get_research_session,
    search_research_history
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Research Assistant",
    page_icon="🔎",
    layout="wide"
)


# ==========================================
# INITIALIZE DATABASE
# ==========================================

initialize_database()


# ==========================================
# SESSION STATE
# ==========================================

if "research_result" not in st.session_state:

    st.session_state.research_result = None

if "selected_session" not in st.session_state:

    st.session_state.selected_session = None


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("AI Research Agent")

    st.caption("Local autonomous research system")

    st.success("Local AI architecture")

    if st.button(
        "New Research",
        use_container_width=True
    ):

        st.session_state.research_result = None

        st.session_state.selected_session = None

        st.session_state["research_topic"] = ""

        st.rerun()

    st.divider()

    st.subheader("Research History")

    search_keyword = st.text_input(
        "Search previous research"
    )

    if search_keyword.strip():

        history = search_research_history(
            search_keyword.strip()
        )

    else:

        history = get_research_history()

    if not history:

        st.info("No research history found.")

    for item in history:

        label = (
            f"#{item['id']} "
            f"{item['topic']}"
        )

        if st.button(
            label,
            key=f"history_{item['id']}",
            use_container_width=True
        ):

            st.session_state.selected_session = (
                item["id"]
            )

            st.session_state.research_result = None

    st.divider()

    st.subheader("System Information")

    st.write("Model: Qwen2.5 1.5B")

    st.write("Inference: Ollama")

    st.write("Database: SQLite")

    st.write("Search: DDGS")

    st.write("Mode: Local")

    st.caption("No paid AI API required.")


# ==========================================
# MAIN PAGE
# ==========================================

st.title("AI Research Assistant")

st.write(
    "An autonomous AI agent that searches, "
    "collects evidence, evaluates research "
    "and generates cited reports."
)

topic = st.text_area(
    "Enter your research topic",
    placeholder=(
        "Example: Best lightweight object "
        "detection models for CPU inference"
    ),
    height=100,
    key="research_topic"
)

start_research = st.button(
    "Start Research",
    type="primary",
    use_container_width=True
)


# ==========================================
# EXECUTE RESEARCH
# ==========================================


# ==========================================
# EXECUTE RESEARCH
# ==========================================

if start_research:

    if not topic.strip():

        st.warning(
            "Please enter a research topic."
        )

    else:

        st.session_state.research_result = None
        st.session_state.selected_session = None

        try:

            st.divider()

            st.subheader("Research Progress")

            progress_bar = st.progress(0)

            status_placeholder = st.empty()

            # Live research metrics

            col1, col2, col3, col4 = st.columns(4)

            source_placeholder = col1.empty()
            evidence_placeholder = col2.empty()
            query_placeholder = col3.empty()
            time_placeholder = col4.empty()

            st.markdown("**Activity Log**")

            activity_placeholder = st.empty()

            activity_logs = []

            start_time = time.perf_counter()

            # ==================================
            # PROGRESS CALLBACK
            # ==================================

            def display_progress(event):

                progress_bar.progress(
                    event["progress"] / 100
                )

                status_placeholder.info(
                    f"{event['stage']}: "
                    f"{event['message']}"
                )

                source_placeholder.metric(
                    "Sources",
                    event["sources"]
                )

                evidence_placeholder.metric(
                    "Evidence",
                    event["evidence"]
                )

                query_placeholder.metric(
                    "Queries",
                    event["queries"]
                )

                elapsed = (
                    time.perf_counter()
                    - start_time
                )

                time_placeholder.metric(
                    "Elapsed Time",
                    f"{elapsed:.1f} s"
                )

                activity_logs.append(
                    f"[{event['timestamp']}] "
                    f"{event['stage']}: "
                    f"{event['message']}"
                )

                activity_placeholder.code(
                    "\n".join(activity_logs[-10:]),
                    language="text"
                )

            # ==================================
            # EXECUTE RESEARCH AGENT
            # ==================================

            result = research_agent(
                topic.strip(),
                progress_callback=display_progress
            )

            # ==================================
            # COMPLETION STATUS
            # ==================================

            progress_bar.progress(100)

            if result.get("session_id") is not None:

                status_placeholder.success(
                    "Research execution completed "
                    "and saved successfully."
                )

            else:

                status_placeholder.warning(
                    "Research completed, but "
                    "database saving failed."
                )

            st.session_state.research_result = (
                result
            )

            st.rerun()

        except Exception as error:

            st.error(
                f"Research execution failed: {error}"
            )



# ==========================================
# DISPLAY NEW RESEARCH RESULTS
# ==========================================

result = st.session_state.research_result

if result is not None:

    evaluation = result["evaluation"]

    findings = result["findings"]

    st.divider()

    st.subheader("Research Results")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Sources",
        len(findings)
    )

    col2.metric(
        "Evaluation Score",
        evaluation.get("overall_score")
        if evaluation.get("overall_score") is not None
        else "N/A"
    )

    col3.metric(
        "Execution Time",
        f"{result['execution_time']:.2f}s"
    )

    col4.metric(
        "Retries",
        result["retries"]
    )

    if evaluation["sufficient"]:

        st.success(
            "Automated evaluator marked "
            "the research as sufficient."
        )

    else:

        st.warning(
            "Research evidence is insufficient. "
            "Conclusions should be treated "
            "as preliminary."
        )

    if result["citations"]["passed"]:

        st.success(
            "Citation ID validation passed."
        )

    else:

        st.warning(
            "Citation validation failed."
        )

    report_tab, source_tab, evaluation_tab = (
        st.tabs([
            "Research Report",
            "Sources and Evidence",
            "Evaluation"
        ])
    )

    # Research report

    with report_tab:

        st.markdown(result["report"])

        st.download_button(
            label="Download Markdown Report",
            data=result["report"],
            file_name="research_report.md",
            mime="text/markdown"
        )

    # Research sources

    with source_tab:

        if not findings:

            st.info("No sources collected.")

        for source in findings:

            source_id = source["source_id"]

            title = source.get(
                "title",
                "Untitled source"
            )

            with st.expander(
                f"[{source_id}] {title}"
            ):

                st.write(source["url"])

                relevance = source.get(
                    "relevance", {}
                )

                score = relevance.get(
                    "score"
                )

                if score is not None:

                    st.write(
                        f"Source relevance: "
                        f"{score:.0%}"
                    )

                st.markdown("**Collected Evidence**")

                for item in source.get(
                    "claims", []
                ):

                    st.write(
                        "- " + item["evidence"]
                    )

    # Research evaluation

    with evaluation_tab:

        st.json(evaluation)

        st.subheader("Research Plan")

        st.json(result["plan"])

        st.subheader("Citation Validation")

        st.json(result["citations"])

    if result.get("session_id") is not None:

        st.caption(
            f"Saved to database as session "
            f"#{result['session_id']}"
        )

    else:

        st.warning(
            "Research completed but could not "
            "be saved to SQLite."
        )


# ==========================================
# DISPLAY SAVED RESEARCH HISTORY
# ==========================================

elif st.session_state.selected_session is not None:

    session = get_research_session(
        st.session_state.selected_session
    )

    if session is None:

        st.error(
            "Research session not found."
        )

    else:

        st.divider()

        st.subheader(
            f"Saved Research #{session['id']}"
        )

        st.write(session["topic"])

        st.caption(
            f"Created: {session['created_at']}"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Sources",
            len(session["sources"])
        )

        col2.metric(
            "Evaluation Score",
            session["evaluation_score"]
            if session["evaluation_score"] is not None
            else "N/A"
        )

        col3.metric(
            "Execution Time",
            f"{session['execution_time']:.2f}s"
        )

        if session["sufficient"]:

            st.success(
                "Previously marked sufficient "
                "by the automated evaluator."
            )

        else:

            st.warning(
                "Saved research contains "
                "insufficient evidence."
            )

        report_tab, sources_tab = st.tabs([
            "Saved Report",
            "Saved Sources"
        ])

        with report_tab:

            st.markdown(
                session["report"] or ""
            )

            st.download_button(
                label="Download Saved Report",
                data=session["report"] or "",
                file_name=(
                    f"research_session_"
                    f"{session['id']}.md"
                ),
                mime="text/markdown"
            )

        with sources_tab:

            for source in session["sources"]:

                with st.expander(
                    f"[{source['citation_id']}] "
                    f"{source['title']}"
                ):

                    st.write(source["url"])

                    score = source.get(
                        "relevance_score"
                    )

                    if score is not None:

                        st.write(
                            f"Source relevance: "
                            f"{score:.0%}"
                        )

                    st.markdown(
                        "**Stored Evidence**"
                    )

                    for evidence in source["evidence"]:

                        st.write(
                            "- " + evidence
                        )


# ==========================================
# INITIAL WELCOME SCREEN
# ==========================================

else:

    st.info(
        "Enter a research topic to start, "
        "or select previous research "
        "from the sidebar."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "AI Research Assistant | "
    "Python · Ollama · SQLite · Streamlit"
)
