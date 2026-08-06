"""AidPilot application shell."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

APP_DIR = Path(__file__).resolve().parent
PAGES_DIR = APP_DIR / "pages"

st.set_page_config(
    page_title="AidPilot",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ---------------------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------------------

if "active_workspace" not in st.session_state:
    st.session_state.active_workspace = "Ask AidPilot"


# ---------------------------------------------------------------------
# GLOBAL STYLES
# ---------------------------------------------------------------------

st.markdown(
    """
    <style>
        /* Hide Streamlit chrome */
        [data-testid="stSidebar"] {
            display: none;
        }

        [data-testid="collapsedControl"] {
            display: none;
        }

        #MainMenu {
            visibility: hidden;
        }

        footer {
            visibility: hidden;
        }

        header {
            visibility: hidden;
        }

        .block-container {
            width: 1450px !important;
            min-width: 1450px !important;
            max-width: 1450px !important;
            padding-top: 2.2rem;
            padding-bottom: 3rem;
        }

        [data-testid="stAppViewContainer"] {
            overflow-x: auto;
        }

        /* Global application background */
        .stApp {
            background:
                radial-gradient(
                    circle at top right,
                    rgba(123, 109, 223, 0.10),
                    transparent 30%
                ),
                #F7F8FC;
        }

        /* Product branding */
        .st-key-application_brand {
            margin-bottom: 0rem;
        }

        .st-key-application_brand
        div[data-testid="stHorizontalBlock"] {
            align-items: center;
            gap: 0.25rem;
        }

        .st-key-application_brand
        [data-testid="stImage"] {
            display: flex;
            justify-content: flex-start;
        }

        .st-key-application_brand
        [data-testid="stImage"] img {
            display: block;
            object-fit: contain;
        }

        .app-brand {
            display: flex;
            flex-direction: column;
            justify-content: center;
            margin: 0;
            padding-left: 1rem;
        }

        .app-brand-title {
            color: #1E2A44;
            font-size: 3.65rem;
            font-weight: 800;
            letter-spacing: -0.12rem;
            line-height: 0.95;
            margin: 0;
        }

        .app-brand-subtitle {
            color: #475467;
            font-size: 1.25rem;
            font-weight: 500;
            line-height: 1.25;
            margin-top: 0.7rem;
        }

        /* =========================================================
           MAIN WORKSPACE NAVIGATION
           ========================================================= */

        .st-key-workspace_navigation {
            background: #FFFFFF;
            border: 1px solid rgba(255, 255, 255, 0.95);
            border-radius: 999px;
            box-shadow: 0 10px 24px rgba(30, 42, 68, 0.10);
            margin-top: 0.5rem;
            margin-bottom: 0.2rem;
            padding: 0.35rem;
        }

        .st-key-workspace_navigation
        div[data-testid="stHorizontalBlock"] {
            align-items: center;
            gap: 0.35rem;
        }

        .st-key-workspace_navigation div.stButton > button {
            background: transparent;
            border: none;
            border-radius: 999px;
            box-shadow: none;
            color: #475467;
            font-size: 1.35rem !important;
            font-weight: 700 !important;
            min-height: 3.4rem;
            padding: 0.65rem 1rem;
            transition:
                background 0.18s ease,
                color 0.18s ease,
                box-shadow 0.18s ease,
                transform 0.18s ease;
        }

        .st-key-workspace_navigation button p {
            font-size: 1.35rem !important;
            font-weight: 700 !important;
        }

        .st-key-workspace_navigation div.stButton > button:hover {
            background: #F5F6FA;
            border: none;
            color: #1E2A44;
            transform: translateY(-1px);
        }

        /* Ask AidPilot active */
        body:has(.workspace-aidpilot-active)
        .st-key-workspace_navigation
        .st-key-workspace_aidpilot
        button[kind="primary"] {
            background: linear-gradient(135deg, #655FF2, #5042E6);
            box-shadow: 0 8px 20px rgba(79, 70, 229, 0.25);
            color: #FFFFFF;
        }

        /* Advisor Dashboard active */
        body:has(.workspace-advisor-active)
        .st-key-workspace_navigation
        .st-key-workspace_advisor
        button[kind="primary"] {
            background: linear-gradient(135deg, #2E9B63, #187647);
            box-shadow: 0 8px 20px rgba(24, 118, 71, 0.24);
            color: #FFFFFF;
        }

        /* Operations active */
        body:has(.workspace-operations-active)
        .st-key-workspace_navigation
        .st-key-workspace_operations
        button[kind="primary"] {
            background: linear-gradient(135deg, #2788E8, #1261B2);
            box-shadow: 0 8px 20px rgba(18, 97, 178, 0.24);
            color: #FFFFFF;
        }

        .st-key-workspace_navigation button[kind="primary"]:hover {
            color: #FFFFFF;
        }

        @media (max-width: 800px) {
            .app-brand-title {
                font-size: 2.35rem;
            }

            .app-brand-subtitle {
                font-size: 1rem;
            }

            .st-key-workspace_navigation button {
                font-size: 0.85rem;
                min-height: 3rem;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------
# GLOBAL HEADER
# ---------------------------------------------------------------------

logo_map = {
    "Ask AidPilot": "aidpilot_compass_purple.png",
    "Advisor Dashboard": "aidpilot_compass_green.png",
    "Operations": "aidpilot_compass_blue.png",
}

active_logo = logo_map.get(
    st.session_state.active_workspace,
    "aidpilot_compass_purple.png",
)

with st.container(key="application_brand"):
    brand_logo, brand_text = st.columns(
        [1.35, 10],
        gap="small",
        vertical_alignment="center",
    )

    with brand_logo:
        st.image(
            APP_DIR / "assets" / active_logo,
            width=150,
        )

    with brand_text:
        st.markdown(
            '<div class="app-brand">'
            '<div class="app-brand-title">AidPilot</div>'
            '<div class="app-brand-subtitle">'
            'AI Financial Aid Platform'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------
# WORKSPACE NAVIGATION
# ---------------------------------------------------------------------

active_workspace = st.session_state.active_workspace

active_class = {
    "Ask AidPilot": "workspace-aidpilot-active",
    "Advisor Dashboard": "workspace-advisor-active",
    "Operations": "workspace-operations-active",
}[active_workspace]

st.markdown(
    f'<div class="{active_class}"></div>',
    unsafe_allow_html=True,
)

with st.container(key="workspace_navigation"):
    aidpilot_column, advisor_column, operations_column = st.columns(3)

    with aidpilot_column:
        if st.button(
            "Ask AidPilot",
            use_container_width=True,
            key="workspace_aidpilot",
            type=(
                "primary"
                if active_workspace == "Ask AidPilot"
                else "secondary"
            ),
        ):
            st.session_state.active_workspace = "Ask AidPilot"
            st.rerun()

    with advisor_column:
        if st.button(
            "Advisor Dashboard",
            use_container_width=True,
            key="workspace_advisor",
            type=(
                "primary"
                if active_workspace == "Advisor Dashboard"
                else "secondary"
            ),
        ):
            st.session_state.active_workspace = "Advisor Dashboard"
            st.rerun()

    with operations_column:
        if st.button(
            "Operations",
            use_container_width=True,
            key="workspace_operations",
            type=(
                "primary"
                if active_workspace == "Operations"
                else "secondary"
            ),
        ):
            st.session_state.active_workspace = "Operations"
            st.rerun()


# ---------------------------------------------------------------------
# WORKSPACE ROUTER
# ---------------------------------------------------------------------

def run_workspace(filename: str) -> None:
    """Execute a workspace file from the Streamlit pages directory."""

    workspace_path = PAGES_DIR / filename

    with workspace_path.open(
        mode="r",
        encoding="utf-8",
    ) as workspace_file:
        workspace_code = workspace_file.read()

    exec(
        compile(
            workspace_code,
            str(workspace_path),
            "exec",
        ),
        globals(),
    )


if st.session_state.active_workspace == "Ask AidPilot":
    run_workspace("1_AidPilot.py")

elif st.session_state.active_workspace == "Advisor Dashboard":
    run_workspace("2_Advisor_Dashboard.py")

elif st.session_state.active_workspace == "Operations":
    run_workspace("3_Operations.py")