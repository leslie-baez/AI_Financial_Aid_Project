"""AidPilot student-facing search and results workspace."""

from __future__ import annotations

import html

import streamlit as st

from utils.retrieval_service import HybridRetrievalService



# ---------------------------------------------------------------------
# INLINE SVG ICONS
# ---------------------------------------------------------------------

TOPIC_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9.5 12 5l9 4.5-9 4.5L3 9.5Z"></path><path d="M7 12v4.2c0 1.2 2.2 2.8 5 2.8s5-1.6 5-2.8V12"></path><path d="M21 9.5v5"></path></svg>'

SOURCE_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9 12 4l9 5"></path><path d="M5 10h14"></path><path d="M6 10v8"></path><path d="M10 10v8"></path><path d="M14 10v8"></path><path d="M18 10v8"></path><path d="M4 19h16"></path></svg>'

SPARKLE_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 13.8 8.2 19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3Z"></path><path d="M19 3v4"></path><path d="M17 5h4"></path><path d="M5 16v3"></path><path d="M3.5 17.5h3"></path></svg>'

CHECKLIST_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="5" width="14" height="15" rx="2"></rect><path d="M9 5V3"></path><path d="M15 5V3"></path><path d="M8 10h8"></path><path d="M8 14h5"></path></svg>'

def render_html(markup: str) -> None:
    """Render compact HTML without Markdown code-block formatting."""
    cleaned = " ".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def escape_text(value: object) -> str:
    return html.escape(str(value))


def create_quick_answer(content: object, limit: int = 430) -> str:
    plain_text = " ".join(str(content).split())
    if len(plain_text) <= limit:
        return plain_text
    shortened = plain_text[:limit].rsplit(" ", 1)[0]
    return f"{shortened}…"


@st.cache_resource
def load_retrieval_service() -> HybridRetrievalService:
    return HybridRetrievalService()


if "aidpilot_view" not in st.session_state:
    st.session_state.aidpilot_view = "search"

if "aidpilot_result" not in st.session_state:
    st.session_state.aidpilot_result = None

if "aidpilot_submitted_question" not in st.session_state:
    st.session_state.aidpilot_submitted_question = ""


render_html(
    """
    <style>
        :root {
            --aidpilot-navy: #1E2A44;
            --aidpilot-purple: #5A46E8;
            --aidpilot-purple-dark: #4D3ED2;
            --aidpilot-purple-soft: #F4F1FF;
            --aidpilot-muted: #667085;
            --aidpilot-border: #E1E5EC;
            --aidpilot-green: #23956B;
            --aidpilot-green-soft: #EFF9F5;
        }

        .st-key-aidpilot_header {
            background: linear-gradient(90deg, #5146E5, #6657F5);
            border-radius: 15px 15px 0 0;
            box-sizing: border-box;
            margin-bottom: -1rem;
            min-height: 4.05rem;
            padding: 0.95rem 1.2rem 1.05rem;
            position: relative;
            z-index: 2;
        }

        .aidpilot-header-title {
            color: #FFFFFF;
            font-size: 1.7rem;
            font-weight: 700;
            letter-spacing: -0.02rem;
            line-height: 1.25;
            margin: 0;
        }

        .st-key-aidpilot_search_workspace,
        .st-key-aidpilot_results_workspace {
            background: #FFFFFF;
            border: 1px solid var(--aidpilot-border);
            border-radius: 0 0 18px 18px;
            box-shadow: 0 14px 35px rgba(30, 42, 68, 0.055);
            padding: 2.15rem 1.4rem 1.5rem;
        }

        .st-key-aidpilot_search_workspace {
            min-height: 830px;
            padding-top: 6rem;
        }

        .aidpilot-search-intro {
            margin: 1.3rem auto 1.6rem;
            max-width: 760px;
            text-align: left;
        }

        .aidpilot-search-question {
            color: var(--aidpilot-navy);
            font-size: 2.25rem;
            font-weight: 800;
            letter-spacing: -0.04rem;
            line-height: 1.15;
            margin-bottom: 0;
        }

        .st-key-aidpilot_search_form {
            margin: 0 auto;
            max-width: 800px;
        }

        .st-key-aidpilot_search_form div[data-testid="stTextArea"] {
            margin: 0;
        }

        .st-key-aidpilot_search_form div[data-testid="stTextArea"] div[data-baseweb="textarea"] {
            background: #FFFFFF !important;
            border: 1.5px solid #C9D0DC !important;
            border-radius: 18px 18px 0 0 !important;
            box-shadow: 0 7px 20px rgba(30, 42, 68, 0.055) !important;
            min-height: 128px !important;
            overflow: hidden !important;
        }

        .st-key-aidpilot_search_form div[data-testid="stTextArea"] textarea {
            background: transparent !important;
            border: 0 !important;
            box-shadow: none !important;
            color: var(--aidpilot-navy) !important;
            font-size: 1.15rem !important;
            height: 275px !important;
            line-height: 1.55 !important;
            min-height: 275px !important;
            padding: 1.1rem 1.2rem !important;
            resize: none !important;
        }

        .st-key-aidpilot_search_form div[data-testid="stTextArea"] div[data-baseweb="textarea"]:focus-within {
            border-color: var(--aidpilot-purple) !important;
            box-shadow: 0 0 0 3px rgba(90, 70, 232, 0.11) !important;
        }

        .aidpilot-example {
            color: var(--aidpilot-muted);
            font-size: 1rem;
            font-style: italic;
            line-height: 1.45;
            margin: 0.65rem 0 1.15rem;
            padding-left: 1.2rem;
        }

        .st-key-aidpilot_search_button {
            margin: 0 auto 1.35rem;
            max-width: 310px;
            margin-top: 3.5rem;
        }

        .st-key-aidpilot_search_button div.stButton > button {
            background: #5743E8;
            border: 0;
            border-radius: 12px;
            box-shadow: 0 9px 20px rgba(87, 67, 232, 0.22);
            color: #FFFFFF;
            min-height: 3.15rem;
        }

        .st-key-aidpilot_search_button div.stButton > button:hover {
            background: #4D3ED2;
            color: #FFFFFF;
        }

        .st-key-aidpilot_search_button div.stButton > button p {
            font-size: 1.25rem !important;
            font-weight: 700 !important;
        }

        .aidpilot-privacy {
            background: #F8F7FF;
            border: 1px solid #C7CEE0;
            border-top: 1px solid #D8DCE8;
            border-radius: 0 0 14px 14px;
            margin-top: -16px;
            padding: 1rem 1.25rem;
        }

        .aidpilot-privacy-title {
            color: var(--aidpilot-navy);
            font-size: 0.98rem;
            font-weight: 750;
            margin-bottom: 0.35rem;
        }

        .aidpilot-privacy-copy {
            color: var(--aidpilot-muted);
            font-size: 0.95rem;
            line-height: 1.55;
        }

        .aidpilot-results-message {
            align-items: center;
            background: var(--aidpilot-green-soft);
            border: 1px solid #CBEBDD;
            border-radius: 11px;
            color: #344054;
            display: flex;
            font-size: 0.95rem;
            font-weight: 600;
            gap: 0.65rem;
            padding: 0.75rem 0.9rem;
        }

        .aidpilot-results-check {
            align-items: center;
            border: 2px solid var(--aidpilot-green);
            border-radius: 50%;
            color: var(--aidpilot-green);
            display: inline-flex;
            font-size: 0.72rem;
            font-weight: 800;
            height: 1.35rem;
            justify-content: center;
            width: 1.35rem;
        }

        .aidpilot-question-summary {
            background: #FAFAFC;
            border: 1px solid var(--aidpilot-border);
            border-left: 4px solid var(--aidpilot-purple);
            border-radius: 10px;
            color: #475467;
            font-size: 0.9rem;
            line-height: 1.5;
            margin: 1rem 0;
            padding: 0.75rem 0.9rem;
        }

        .aidpilot-column-subheader {
            background: linear-gradient(90deg, #5146E5, #6657F5);
            border-radius: 14px 14px 0 0;
            color: #FFFFFF;
            font-size: 1.18rem;
            font-weight: 750;
            line-height: 1.25;
            margin: 0;
            padding: 0.85rem 1rem;
        }

        .aidpilot-results-card {
            background: #FFFFFF;
            border: 1px solid var(--aidpilot-border);
            border-radius: 0 0 14px 14px;
            min-height: 500px;
            padding: 1.15rem;
        }

        .student-guidance-stack {
            background: #FFFFFF;
            border: none;
            border-radius: 0;
            margin: 0;
            padding: 0.2rem 0.15rem 0.1rem;
        }

        .student-guidance-section {
            display: grid;
            gap: 1rem;
            grid-template-columns: 3.25rem 1fr;
            padding: 1.2rem 0;
        }

        .student-guidance-section + .student-guidance-section {
            border-top: 1px solid #E3E7EE;
        }

        .student-guidance-icon {
            align-items: center;
            background: #F2F0FC;
            border-radius: 12px;
            color: var(--aidpilot-purple);
            display: flex;
            flex-shrink: 0;
            height: 3.25rem;
            justify-content: center;
            width: 3.25rem;
        }

        .student-guidance-icon svg {
            fill: none;
            height: 1.65rem;
            stroke: currentColor;
            stroke-linecap: round;
            stroke-linejoin: round;
            stroke-width: 1.8;
            width: 1.65rem;
        }

        .student-guidance-body {
            min-width: 0;
        }

        .student-guidance-title {
            color: #7B6CE6;
            font-size: 1.25rem;
            font-weight: 750;
            line-height: 1.25;
            margin: 0 0 0.55rem;
        }

        .student-guidance-copy {
            color: #344054;
            font-size: 1rem;
            line-height: 1.65;
            margin: 0;
        }

        .student-guidance-list {
            list-style: none;
            margin: 0.15rem 0 0;
            padding: 0;
        }

        .student-guidance-list-item {
            align-items: flex-start;
            color: #344054;
            display: flex;
            font-size: 0.98rem;
            gap: 0.65rem;
            line-height: 1.5;
            margin-bottom: 0.5rem;
        }

        .student-guidance-list-item:last-child {
            margin-bottom: 0;
        }

        .student-guidance-check {
            align-items: center;
            border: 1.6px solid #7B6CE6;
            border-radius: 50%;
            color: #7B6CE6;
            display: inline-flex;
            flex: 0 0 auto;
            font-size: 0.68rem;
            font-weight: 800;
            height: 1.15rem;
            justify-content: center;
            margin-top: 0.18rem;
            width: 1.15rem;
        }

        .student-meta-row {
            border-bottom: 1px solid #E3E7EE;
            display: grid;
            grid-template-columns: 1fr 1fr;
            margin-bottom: 0.2rem;
            padding-bottom: 1.15rem;
        }

        .student-meta-item {
            align-items: center;
            display: grid;
            gap: 0.85rem;
            grid-template-columns: 3.25rem 1fr;
            min-width: 0;
            padding-right: 1.25rem;
        }

        .student-meta-item + .student-meta-item {
            border-left: 1px solid #E3E7EE;
            padding-left: 1.25rem;
            padding-right: 0;
        }

        .student-meta-icon {
            align-items: center;
            background: #F2F0FC;
            border-radius: 50%;
            color: #7B6CE6;
            display: flex;
            height: 3.25rem;
            justify-content: center;
            width: 3.25rem;
        }

        .student-meta-icon svg {
            fill: none;
            height: 1.7rem;
            stroke: currentColor;
            stroke-linecap: round;
            stroke-linejoin: round;
            stroke-width: 1.8;
            width: 1.7rem;
        }

        .student-meta-item.source .student-meta-icon {
            background: #EAF4FD;
            color: #3F7FD7;
        }

        .student-meta-label {
            color: #667085;
            font-size: 0.76rem;
            font-weight: 600;
            margin-bottom: 0.2rem;
        }

        .student-meta-value {
            color: var(--aidpilot-navy);
            font-size: 1rem;
            font-weight: 750;
            line-height: 1.3;
            overflow-wrap: anywhere;
        }

        .aidpilot-full-title {
            color: var(--aidpilot-navy);
            font-size: 1.18rem;
            font-weight: 800;
            line-height: 1.35;
            margin-bottom: 0.8rem;
        }

        .aidpilot-full-copy {
            color: #344054;
            font-size: 0.97rem;
            line-height: 1.7;
            margin: 0;
        }

        .aidpilot-source-note {
            background: var(--aidpilot-purple-soft);
            border: 1px solid rgba(90, 70, 232, 0.15);
            border-radius: 10px;
            color: #586176;
            font-size: 0.85rem;
            line-height: 1.55;
            margin-top: 1rem;
            padding: 0.85rem 0.9rem;
        }

        .st-key-aidpilot_new_question div.stButton > button,
        .st-key-aidpilot_source_button div[data-testid="stLinkButton"] > a {
            background: #FFFFFF;
            border: 1px solid var(--aidpilot-purple);
            border-radius: 10px;
            color: var(--aidpilot-purple);
            font-weight: 700;
        }

        @media (max-width: 800px) {
            .aidpilot-search-question { font-size: 1.7rem; }
            .aidpilot-meta-grid { grid-template-columns: 1fr; }
        }
    </style>
    """
)


with st.container(key="aidpilot_header"):
    render_html('<div class="aidpilot-header-title">Welcome to AidPilot</div>')


if st.session_state.aidpilot_view == "search":
    with st.container(key="aidpilot_search_workspace"):
        render_html(
            """
            <div class="aidpilot-search-intro">
                <div class="aidpilot-search-question">How can I help you today?</div>
            </div>
            """
        )

        with st.container(key="aidpilot_search_form"):
            student_question = st.text_area(
                label="Financial aid question",
                label_visibility="collapsed",
                placeholder="Example: Why has my Pell Grant not been disbursed yet?",
                height=128,
                key="aidpilot_question_input",
            )

            render_html(
                """
                <div class="aidpilot-privacy">
                    <div class="aidpilot-privacy-title">ⓘ Privacy Notice</div>
                    <div class="aidpilot-privacy-copy">
                        Do not include Social Security numbers or other private information.
                    </div>
                </div>
                """
            )


        with st.container(key="aidpilot_search_button"):
            search_button = st.button(
                "Ask AidPilot",
                type="primary",
                use_container_width=True,
                key="aidpilot_submit_question",
            )

        

        if search_button:
            question = student_question.strip()
            if not question:
                st.warning("Enter a financial aid question before selecting Ask AidPilot.")
            else:
                try:
                    with st.spinner("Finding your answer..."):
                        retrieval_service = load_retrieval_service()
                        result = retrieval_service.retrieve(question)

                    st.session_state.aidpilot_submitted_question = question
                    st.session_state.aidpilot_result = dict(result)
                    st.session_state.aidpilot_view = "results"
                    st.rerun()
                except FileNotFoundError:
                    st.error(
                        "AidPilot is not fully configured because one or more required project files "
                        "could not be found. Please verify that the database has been built and the "
                        "classification model has been trained."
                    )
                except ValueError as error:
                    st.error(str(error))
                except Exception:
                    st.error(
                        "AidPilot could not process the inquiry. "
                        "Please try again or rephrase your question."
                    )

else:
    result = st.session_state.aidpilot_result
    question = st.session_state.aidpilot_submitted_question

    if not result:
        st.session_state.aidpilot_view = "search"
        st.rerun()

    safe_question = escape_text(question)
    safe_category = escape_text(result.get("category", ""))
    safe_title = escape_text(result.get("title", ""))
    safe_source = escape_text(result.get("source", ""))
    safe_quick_answer = escape_text(create_quick_answer(result.get("content", "")))
    safe_full_content = escape_text(result.get("content", "")).replace("\n", "<br>")

    with st.container(key="aidpilot_results_workspace"):
        top_message, top_action = st.columns([4.7, 1.3], gap="medium", vertical_alignment="center")

        with top_message:
            render_html(
                """
                <div class="aidpilot-results-message">
                    <span class="aidpilot-results-check">✓</span>
                    <span>Here's what I found for you.</span>
                </div>
                """
            )

        with top_action:
            with st.container(key="aidpilot_new_question"):
                if st.button("Ask Another Question", use_container_width=True, key="aidpilot_reset_search"):
                    st.session_state.aidpilot_view = "search"
                    st.session_state.aidpilot_result = None
                    st.session_state.aidpilot_submitted_question = ""
                    st.session_state.aidpilot_question_input = ""
                    st.rerun()

        render_html(
            f'<div class="aidpilot-question-summary"><strong>Your question:</strong> {safe_question}</div>'
        )

        summary_column, explanation_column = st.columns([0.92, 1.08], gap="large")

        with summary_column:
            render_html(
                f"""
                <div class="aidpilot-column-subheader">
                    Your Guidance
                </div>

                <div class="aidpilot-results-card">

                    <div class="student-guidance-stack">

                        <div class="student-meta-row">

                            <div class="student-meta-item">
                                <div class="student-meta-icon">
                                    {TOPIC_ICON}
                                </div>

                                <div>
                                    <div class="student-meta-label">
                                        Topic
                                    </div>

                                    <div class="student-meta-value">
                                        {safe_category}
                                    </div>
                                </div>
                            </div>

                            <div class="student-meta-item source">
                                <div class="student-meta-icon">
                                    {SOURCE_ICON}
                                </div>

                                <div>
                                    <div class="student-meta-label">
                                        Source
                                    </div>

                                    <div class="student-meta-value">
                                        {safe_source}
                                    </div>
                                </div>
                            </div>

                        </div>

                        <section class="student-guidance-section">

                            <div class="student-guidance-icon">
                                {SPARKLE_ICON}
                            </div>

                            <div class="student-guidance-body">

                                <div class="student-guidance-title">
                                    Quick Answer
                                </div>

                                <p class="student-guidance-copy">
                                    {safe_quick_answer}
                                </p>

                            </div>

                        </section>

                        <section class="student-guidance-section">

                            <div class="student-guidance-icon">
                                {CHECKLIST_ICON}
                            </div>

                            <div class="student-guidance-body">

                                <div class="student-guidance-title">
                                    What to Check
                                </div>

                                <ul class="student-guidance-list">

                                    <li class="student-guidance-list-item">
                                        <span class="student-guidance-check">✓</span>
                                        <span>
                                            Review your financial aid To-Do List
                                            for missing forms or documents.
                                        </span>
                                    </li>

                                    <li class="student-guidance-list-item">
                                        <span class="student-guidance-check">✓</span>
                                        <span>
                                            Confirm your enrollment and eligible units.
                                        </span>
                                    </li>

                                    <li class="student-guidance-list-item">
                                        <span class="student-guidance-check">✓</span>
                                        <span>
                                            Check your school's disbursement schedule.
                                        </span>
                                    </li>

                                    <li class="student-guidance-list-item">
                                        <span class="student-guidance-check">✓</span>
                                        <span>
                                            Contact the Financial Aid Office if
                                            everything appears complete.
                                        </span>
                                    </li>

                                </ul>

                            </div>

                        </section>

                    </div>

                </div>
                """
            )

        with explanation_column:
            render_html(
                f"""
                <div class="aidpilot-column-subheader">
                    Full Explanation &amp; Source
                </div>

                <div class="aidpilot-results-card">
                    <div class="aidpilot-full-title">{safe_title}</div>
                    <div class="aidpilot-full-copy">{safe_full_content}</div>
                    <div class="aidpilot-source-note">
                        <strong>Topic:</strong> {safe_category}<br>
                        <strong>Source:</strong> {safe_source}<br><br>
                        AidPilot provides general financial aid information from public resources.
                        Contact your Financial Aid Office for assistance specific to your account.
                    </div>
                </div>
                """
            )

            if result.get("url"):
                with st.container(key="aidpilot_source_button"):
                    st.link_button("View Original Source", result["url"], use_container_width=True)
