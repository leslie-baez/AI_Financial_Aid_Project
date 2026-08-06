"""Shared AidPilot workspace navigation."""

from __future__ import annotations

import streamlit as st


def render_workspace_navigation() -> None:
    """Render AidPilot branding and custom workspace navigation."""

    st.markdown(
        """
        <style>
            .workspace-brand {
                margin: 0 auto 1.1rem;
                max-width: 1180px;
                text-align: left;
            }

            .workspace-brand-name {
                background: linear-gradient(
                    90deg,
                    #4F46E5,
                    #7B6DDF
                );
                -webkit-background-clip: text;
                background-clip: text;
                color: transparent;
                font-size: 2.7rem;
                font-weight: 800;
                letter-spacing: -0.08rem;
                line-height: 1;
                margin: 0;
            }

            .workspace-brand-subtitle {
                color: #1E2A44;
                font-size: 1.15rem;
                font-weight: 500;
                margin-top: 0.55rem;
            }

            .workspace-nav-label {
                color: #667085;
                font-size: 0.7rem;
                font-weight: 800;
                letter-spacing: 0.09rem;
                margin-bottom: 0.45rem;
                text-transform: uppercase;
            }

            div[data-testid="stPageLink"] {
                width: 100%;
            }

            div[data-testid="stPageLink"] a {
                align-items: center;
                background: transparent;
                border: 0;
                border-radius: 999px;
                color: #475467;
                display: flex;
                font-size: 1rem;
                font-weight: 750;
                justify-content: center;
                min-height: 3.25rem;
                padding: 0.75rem 1rem;
                text-align: center;
                text-decoration: none;
                transition:
                    background 0.18s ease,
                    box-shadow 0.18s ease,
                    color 0.18s ease,
                    transform 0.18s ease;
            }

            div[data-testid="stPageLink"] a:hover {
                background: rgba(123, 109, 223, 0.09);
                color: #1E2A44;
                transform: translateY(-1px);
            }

            div[data-testid="stPageLink"] a[aria-current="page"] {
                background: linear-gradient(
                    135deg,
                    #655FF2,
                    #5042E6
                );
                box-shadow: 0 8px 18px rgba(79, 70, 229, 0.2);
                color: #FFFFFF;
            }

            div[data-testid="stPageLink"]
            a[aria-current="page"] svg {
                color: #FFFFFF;
            }

            .workspace-nav-shell {
                background: rgba(255, 255, 255, 0.62);
                border: 1px solid rgba(255, 255, 255, 0.8);
                border-radius: 999px;
                box-shadow: 0 7px 20px rgba(30, 42, 68, 0.06);
                margin-bottom: 1.8rem;
                padding: 0.42rem;
            }

            @media (max-width: 780px) {
                .workspace-brand-name {
                    font-size: 2.15rem;
                }

                .workspace-brand-subtitle {
                    font-size: 1rem;
                }

                div[data-testid="stPageLink"] a {
                    font-size: 0.86rem;
                    min-height: 2.9rem;
                    padding: 0.65rem 0.4rem;
                }
            }
        </style>

        <section class="workspace-brand">
            <h1 class="workspace-brand-name">
                AidPilot
            </h1>

            <div class="workspace-brand-subtitle">
                AI Financial Aid Platform
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="workspace-nav-shell">',
        unsafe_allow_html=True,
    )

    aidpilot_col, advisor_col, operations_col = st.columns(3)

    with aidpilot_col:
        st.page_link(
            "pages/0_AidPilot.py",
            label="🟣 AidPilot",
            use_container_width=True,
        )

    with advisor_col:
        st.page_link(
            "pages/1_Advisor_Dashboard.py",
            label="🟢 Advisor Dashboard",
            use_container_width=True,
        )

    with operations_col:
        st.page_link(
            "pages/2_Operations.py",
            label="🔵 Operations",
            use_container_width=True,
        )

    st.markdown(
        "</div>",
        unsafe_allow_html=True,
    )