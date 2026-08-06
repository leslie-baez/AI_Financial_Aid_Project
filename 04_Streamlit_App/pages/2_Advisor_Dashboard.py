"""AidPilot Advisor Dashboard."""

from __future__ import annotations

from datetime import date
import html

import altair as alt
import pandas as pd
import streamlit as st

from utils.analytics_service import (
    get_category_distribution,
    get_inquiry_trends,
)


def render_html(markup: str) -> None:
    """Render custom HTML without Markdown code-block formatting."""
    cleaned_markup = " ".join(
        line.strip()
        for line in markup.splitlines()
        if line.strip()
    )
    st.markdown(cleaned_markup, unsafe_allow_html=True)


def safe_text(value: object) -> str:
    if pd.isna(value):
        return ""
    return html.escape(str(value))


@st.cache_data(ttl=300)
def load_advisor_dashboard_data() -> dict:
    return {
        "inquiry_trends": get_inquiry_trends(),
        "category_distribution": get_category_distribution(),
    }


WARNING_ICON = """
<svg viewBox="0 0 24 24" aria-hidden="true">
    <path d="M12 3 2.7 20h18.6L12 3z"></path>
    <path d="M12 9v4"></path>
    <path d="M12 17h.01"></path>
</svg>
"""

CLOCK_ICON = """
<svg viewBox="0 0 24 24" aria-hidden="true">
    <circle cx="12" cy="12" r="8.5"></circle>
    <path d="M12 7.5v5l3.5 2"></path>
</svg>
"""

INFO_ICON = """
<svg viewBox="0 0 24 24" aria-hidden="true">
    <circle cx="12" cy="12" r="8.5"></circle>
    <path d="M12 11v5"></path>
    <path d="M12 8h.01"></path>
</svg>
"""

BOOK_ICON = """
<svg viewBox="0 0 24 24" aria-hidden="true">
    <path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H11v16H6.5A2.5 2.5 0 0 0 4 21.5z"></path>
    <path d="M20 5.5A2.5 2.5 0 0 0 17.5 3H13v16h4.5a2.5 2.5 0 0 1 2.5 2.5z"></path>
</svg>
"""

CHART_ICON = """
<svg viewBox="0 0 24 24" aria-hidden="true">
    <path d="M4 20h16"></path>
    <path d="M5 16l4-5 3 3 6-8"></path>
</svg>
"""

DOWNLOAD_ICON = """
<svg viewBox="0 0 24 24" aria-hidden="true">
    <path d="M12 3v11"></path>
    <path d="m8 10 4 4 4-4"></path>
    <path d="M5 18v2h14v-2"></path>
</svg>
"""


render_html(
    """
    <style>
        :root {
            --advisor-green: #087342;
            --advisor-green-dark: #075E37;
            --advisor-green-soft: #EAF6EF;
            --advisor-navy: #1E2A44;
            --advisor-muted: #667085;
            --advisor-border: #E2E7E4;
            --advisor-warning: #F59E0B;
            --advisor-danger: #E5484D;
            --advisor-info: #2589D8;
        }

        .st-key-advisor_shell { margin-top: 0rem; }

        .st-key-advisor_header {
            background: linear-gradient(90deg, #075E37, #0A7A47);
            border-radius: 15px 15px 0 0;
            margin-bottom: 0 !important;
            padding: 0.72rem 1rem;
            position: relative;
            z-index: 2;

            display: flex;
            align-items: center;
        }

        .st-key-advisor_header div[data-testid="stHorizontalBlock"] {
            align-items: center;
        }

        .advisor-header-title {
            color: #FFFFFF;
            font-size: 1.7rem;
            font-weight: 700;
            letter-spacing: -0.02rem;
            line-height: 1.2;
            transform: translateY(-0.35rem);
        }

        .st-key-advisor_header div[data-testid="stDateInput"] > div {
            background: #FFFFFF;
            border-radius: 9px;
        }

        .st-key-advisor_header div[data-testid="stDateInput"] input {
            color: var(--advisor-green-dark);
            font-weight: 650;
        }

        .st-key-advisor_header div[data-testid="stPopover"] button {
            background: #FFFFFF;
            border: 1px solid #FFFFFF;
            border-radius: 9px;
            color: var(--advisor-green-dark);
            font-weight: 650;
            min-height: 2.65rem;
        }

        .st-key-advisor_body {
            background: #FFFFFF;
            border: 1px solid var(--advisor-border);
            border-top: 0;
            border-radius: 0 0 18px 18px;
            box-shadow: 0 14px 35px rgba(30, 42, 68, 0.055);
            margin-top: -1rem !important;
            min-height: 830px;
            padding: 2.2rem 1.15rem 1rem;
            position: relative;
            z-index: 1;
        }

        .advisor-section-header {
            align-items: center;
            display: flex;
            justify-content: space-between;
            margin-bottom: 0.8rem;
        }

        .advisor-section-title {
            color: var(--advisor-navy);
            font-size: 1.45rem;
            font-weight: 750;
        }

        .advisor-section-title span { font-weight: 500; }

        .advisor-view-all {
            color: var(--advisor-green);
            font-size: 0.78rem;
            font-weight: 700;
        }

        .advisor-concern-card {
            background: #FFFFFF;
            border: 1px solid var(--advisor-border);
            border-radius: 12px;
            box-sizing: border-box;
            min-height: 110px;
            position: relative;
            padding: 0.9rem 0.7rem 0.8rem 2.85rem;
        }

        .advisor-concern-rank {
            align-items: center;
            background: var(--advisor-green-soft);
            border-radius: 50%;
            color: var(--advisor-green-dark);
            display: flex;
            font-size: 1.05rem;
            font-weight: 800;
            height: 2rem;
            justify-content: center;
            left: 0.7rem;
            position: absolute;
            top: 0.75rem;
            width: 2rem;
        }

        .advisor-concern-name {
            color: var(--advisor-navy);
            font-size: 1.05rem;
            font-weight: 750;
            margin-bottom: 0.45rem;
            margin-left: 1rem;
        }

        .advisor-concern-count {
            color: #536078;
            font-size: 1rem;
            margin-bottom: 0.38rem;
            margin-left: 1rem;
        }

        .advisor-concern-share {
            color: var(--advisor-green);
            font-size: 1rem;
            font-weight: 750;
            margin-left: 1rem;
        }

        .st-key-concerns_panel,
        .st-key-topic_panel,
        .st-key-volume_panel,
        .st-key-alerts_panel,
        .st-key-actions_panel {
            background: #FFFFFF;
            border: 1px solid var(--advisor-border);
            border-radius: 14px;
            box-sizing: border-box;
            padding: 1rem;
        }

        .st-key-alerts_panel {
            padding-bottom: 2rem;
        }

        .st-key-actions_panel {
            padding-bottom: 2rem;
        }

        .advisor-panel-title {
            color: var(--advisor-navy);
            font-size: 1.45rem;
            font-weight: 750;
            margin-bottom: 0.2rem;
        }

        .advisor-panel-subtitle {
            color: var(--advisor-muted);
            font-size: 0.76rem;
            line-height: 1.35;
            margin-bottom: 0.6rem;
        }

        .topic-legend {
            display: grid;
            gap: 0.55rem;
            grid-template-columns: 180px 110px 110px;
            margin-top: 0.7rem;
        }

        .topic-legend-header {
            color: var(--advisor-muted);
            font-size: 1rem;
            font-weight: 700;
        }

        .topic-legend-cell {
            color: var(--advisor-navy);
            font-size: 1rem;
        }

        .topic-name {
            align-items: center;
            display: flex;
            gap: 0.45rem;
        }

        .topic-dot {
            border-radius: 50%;
            flex: 0 0 auto;
            height: 0.65rem;
            width: 0.65rem;
        }

        .topic-number { text-align: left; }

        .advisor-alerts-heading {
            color: var(--advisor-navy);
            font-size: 1.45rem;
            font-weight: 750;
            margin-bottom: 0.85rem;
        }


        /* ---------------------------------------------------------
           Polished vertical cards for Insights and Actions
           --------------------------------------------------------- */

        .st-key-alerts_panel,
        .st-key-actions_panel {
            max-width: none;
            width: 100%;
        }

        .advisor-alert-grid,
        .advisor-action-grid {
            display: grid;
            gap: 1rem;
            grid-template-columns: repeat(3, minmax(0, 1fr));
        }

        .advisor-alert-card {
            align-items: flex-start;
            background: #FFFFFF;
            border: 1px solid var(--advisor-border);
            border-radius: 14px;
            box-sizing: border-box;
            display: flex;
            flex-direction: column;
            min-height: 200px;
            padding: 2.2rem 1.15rem 1.4rem;
        }

        .advisor-alert-heading {
            align-items: center;
            display: flex;
            gap: 0.75rem;
            margin-bottom: 0.8rem;
        }


        .advisor-alert-icon {
            align-items: center;
            border-radius: 50%;
            display: flex;
            height: 2.6rem;
            justify-content: center;
            width: 2.6rem;
        }

        .advisor-alert-icon svg {
            fill: none;
            height: 1.45rem;
            stroke: currentColor;
            stroke-linecap: round;
            stroke-linejoin: round;
            stroke-width: 1.85;
            width: 1.45rem;
        }

        .advisor-alert-icon.warning {
            background: #FFF4DF;
            color: var(--advisor-warning);
        }

        .advisor-alert-icon.danger {
            background: #FDEBEC;
            color: var(--advisor-danger);
        }

        .advisor-alert-icon.info {
            background: #EAF4FD;
            color: var(--advisor-info);
        }

        .advisor-alert-title {
            color: var(--advisor-navy);
            font-size: 1.2rem;
            font-weight: 760;
            line-height: 1.35;
            margin-bottom: 0rem;
        }

        .advisor-alert-copy {
            color: #475467;
            font-size: 1rem;
            line-height: 1.55;
            margin-bottom: 0.9rem;
            max-width: 240px;
            margin-left: 3.35rem;
        }

        .advisor-alert-link {
            color: var(--advisor-green);
            font-size: 0.92rem;
            font-weight: 700;
            margin-top: 1.5rem;
            margin-left: 3.8rem;
            text-align: left;
        }

        .advisor-action-row {
            align-items: flex-start;
            background: #FFFFFF;
            border: 1px solid var(--advisor-border);
            border-radius: 14px;
            box-sizing: border-box;
            display: flex;
            flex-direction: column;
            min-height: 190px;
            padding: 1.5rem 1rem 0.95rem;
            position: relative;
        }

        .advisor-action-heading {
            align-items: center;
            display: flex;
            gap: 0.75rem;
            margin-bottom: 0.8rem;
        }

        .advisor-action-icon {
            align-items: center;
            background: var(--advisor-green-soft);
            border-radius: 50%;
            color: var(--advisor-green);
            display: flex;
            height: 2.6rem;
            justify-content: center;
            width: 2.6rem;
        }

        .advisor-action-icon svg {
            fill: none;
            height: 1.45rem;
            stroke: currentColor;
            stroke-linecap: round;
            stroke-linejoin: round;
            stroke-width: 1.8;
            width: 1.45rem;
        }

        .advisor-action-label {
            color: var(--advisor-navy);
            font-size: 1.2rem;
            font-weight: 720;
            line-height: 1.35;
            margin-bottom: 0rem;
        }

        .advisor-action-copy {
            color: #667085;
            font-size: 1rem;
            line-height: 1.5;
            max-width: 235px;
            margin-left: 3.35rem;
            padding-right: 1.5rem;
        }

        .advisor-action-arrow {
            bottom: 0.9rem;
            color: var(--advisor-green);
            font-size: 0.92rem;
            font-weight: 750;
            position: absolute;
            left: 4.75rem;
        }

        .advisor-alert-card,
        .advisor-action-row {
            transition:
                border-color 0.18s ease,
                box-shadow 0.18s ease,
                transform 0.18s ease;
        }

        .advisor-alert-card:hover,
        .advisor-action-row:hover {
            border-color: #C9D9D0;
            box-shadow: 0 8px 18px rgba(30, 42, 68, 0.06);
            transform: translateY(-1px);
        }

        .advisor-footer {
            color: #7A8496;
            font-size: 0.7rem;
            line-height: 1.4;
            margin-top: 0.85rem;
        }

        .advisor-spacer { height: 0.85rem; }


        /* ---------------------------------------------------------
           Advisor vertical submenu
           --------------------------------------------------------- */

        .st-key-advisor_nav {
            background: #F6FAF7;
            border: 1px solid var(--advisor-border);
            border-radius: 14px;
            padding: 0.75rem;
        }

        .advisor-nav-label {
            color: var(--advisor-muted);
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.08rem;
            margin-bottom: 0.55rem;
            text-transform: uppercase;
        }

        .st-key-advisor_nav div.stButton {
            margin-bottom: 0.4rem;
        }

        .st-key-advisor_nav div.stButton > button {
            border: 0;
            border-radius: 10px;
            box-shadow: none;
            color: #475467;
            font-size: 1.3rem;
            font-weight: 650;
            justify-content: flex-start !important;
            min-height: 3rem;
            padding-left: 1.5rem !important;
            text-align: left;
        }

        .st-key-advisor_nav div.stButton > button > div {
            justify-content: flex-start !important;
            width: 100% !important;
        }

        .st-key-advisor_nav div.stButton > button p {
            align-items: center;
            display: flex;
            gap: 0.65rem;
            font-size: 1.3rem !important;
        }

        .st-key-advisor_nav div.stButton > button p span {
            font-size: 1.5rem !important;
            width: 1.8rem !important;
            min-width: 1.8rem !important;
            flex: 0 0 1.8rem !important;
            text-align: center;
        }

        .st-key-advisor_nav div.stButton > button:hover {
            background: #EAF6EF;
            color: var(--advisor-green-dark);
        }

        .st-key-advisor_nav div.stButton > button[kind="primary"] {
            background: var(--advisor-green);
            color: #FFFFFF;
        }

        .st-key-advisor_nav div.stButton > button[kind="primary"]:hover {
            background: var(--advisor-green-dark);
            color: #FFFFFF;
        }

        .advisor-content-heading {
            color: var(--advisor-navy);
            font-size: 1.35rem;
            font-weight: 800;
            line-height: 1.2;
            margin-bottom: 0.25rem;
        }

        .advisor-content-subtitle {
            color: var(--advisor-muted);
            font-size: 0.85rem;
            line-height: 1.5;
            margin-bottom: 1rem;
        }

        @media (max-width: 900px) {
            .advisor-header-title { font-size: 1.35rem; }

            .advisor-alert-grid,
            .advisor-action-grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
    """
)


try:
    dashboard_data = load_advisor_dashboard_data()
except FileNotFoundError as error:
    st.error(str(error))
    st.stop()
except Exception:
    st.error(
        "The Advisor Dashboard could not load project data. "
        "Please verify that the database and project files are available."
    )
    st.stop()


inquiry_trends = dashboard_data["inquiry_trends"].copy()
category_distribution = dashboard_data["category_distribution"].copy()

if not inquiry_trends.empty:
    inquiry_trends["inquiry_date"] = pd.to_datetime(
        inquiry_trends["inquiry_date"],
        errors="coerce",
    )
    inquiry_trends = inquiry_trends.dropna(subset=["inquiry_date"])


with st.container(key="advisor_shell"):

    with st.container(key="advisor_header"):
        header_title, date_column, filter_column = st.columns(
            [6.2, 2.1, 1.0],
            vertical_alignment="center",
        )

        with header_title:
            render_html(
                """
                <div class="advisor-header-title">
                    Advisor Dashboard
                </div>
                """
            )

        if inquiry_trends.empty:
            minimum_date = date(2026, 1, 1)
            maximum_date = date(2026, 12, 31)
        else:
            minimum_date = inquiry_trends["inquiry_date"].min().date()
            maximum_date = inquiry_trends["inquiry_date"].max().date()

        with date_column:
            selected_dates = st.date_input(
                "Date range",
                value=(minimum_date, maximum_date),
                min_value=minimum_date,
                max_value=maximum_date,
                label_visibility="collapsed",
                key="advisor_date_range",
            )

        with filter_column:
            with st.popover("⚲ Filters", use_container_width=True):
                available_topics = (
                    category_distribution["category"].astype(str).tolist()
                    if not category_distribution.empty
                    else []
                )

                selected_topics = st.multiselect(
                    "Financial Aid Topics",
                    options=available_topics,
                    default=available_topics,
                    key="advisor_topic_filter",
                )

                st.caption("Select which topics appear in the dashboard.")

    if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
        start_date, end_date = selected_dates
    else:
        start_date = minimum_date
        end_date = maximum_date

    filtered_trends = inquiry_trends.copy()
    if not filtered_trends.empty:
        filtered_trends = filtered_trends[
            (filtered_trends["inquiry_date"].dt.date >= start_date)
            & (filtered_trends["inquiry_date"].dt.date <= end_date)
        ]

    filtered_distribution = category_distribution.copy()
    if not filtered_distribution.empty and selected_topics:
        filtered_distribution = filtered_distribution[
            filtered_distribution["category"].astype(str).isin(selected_topics)
        ]


    with st.container(key="advisor_body"):

        if "advisor_section" not in st.session_state:
            st.session_state.advisor_section = "Overview"

        nav_column, content_column = st.columns(
            [1.0, 4.35],
            gap="medium",
        )

        # -------------------------------------------------------------
        # LEFT SUBMENU
        # -------------------------------------------------------------

        with nav_column:

            with st.container(key="advisor_nav"):

                nav_items = [
                    ("Overview", "Overview", ":material/home:"),
                    ("Trends", "Trends", ":material/trending_up:"),
                    ("Insights", "Insights", ":material/lightbulb:"),
                    ("Actions", "Actions", ":material/bolt:"),
                ]

                for label, value, icon in nav_items:

                    is_active = (
                        st.session_state.advisor_section == value
                    )

                    if st.button(
                        label,
                        key=f"advisor_nav_{value.lower()}",
                        use_container_width=True,
                        type="primary" if is_active else "secondary",
                        icon=icon,
                    ):
                        st.session_state.advisor_section = value
                        st.rerun()

        selected_section = st.session_state.advisor_section

        # -------------------------------------------------------------
        # RIGHT CONTENT
        # -------------------------------------------------------------

        with content_column:

            # =========================================================
            # OVERVIEW
            # Top Student Concerns + Topic Distribution
            # =========================================================

            if selected_section == "Overview":

                # -----------------------------------------------------
                # TOP STUDENT CONCERNS
                # -----------------------------------------------------

                with st.container(key="concerns_panel"):

                    render_html(
                        """
                        <div class="advisor-section-header">
                            <div class="advisor-section-title">
                                Top Student Concerns
                                <span>(by volume)</span>
                            </div>
                            <div class="advisor-view-all">View all</div>
                        </div>
                        """
                    )

                    if filtered_distribution.empty:
                        st.info(
                            "No topic data is available for the selected filters."
                        )
                    else:
                        top_concerns = (
                            filtered_distribution
                            .sort_values("inquiry_count", ascending=False)
                            .head(5)
                            .copy()
                        )

                        topic_total = max(
                            int(filtered_distribution["inquiry_count"].sum()),
                            1,
                        )

                        concern_columns = st.columns(5, gap="small")

                        for rank, (column, (_, concern)) in enumerate(
                            zip(
                                concern_columns,
                                top_concerns.iterrows(),
                            ),
                            start=1,
                        ):
                            inquiry_count = int(
                                concern["inquiry_count"]
                            )

                            share = (
                                inquiry_count
                                / topic_total
                                * 100
                            )

                            with column:
                                render_html(
                                    f"""
                                    <div class="advisor-concern-card">
                                        <div class="advisor-concern-rank">
                                            {rank}
                                        </div>

                                        <div class="advisor-concern-name">
                                            {safe_text(concern["category"])}
                                        </div>

                                        <div class="advisor-concern-count">
                                            {inquiry_count:,} inquiries
                                        </div>

                                        <div class="advisor-concern-share">
                                            {share:.1f}%
                                        </div>
                                    </div>
                                    """
                                )

                    render_html(
                        '<div class="advisor-spacer"></div>'
                    )

                # -----------------------------------------------------
                # TOPIC DISTRIBUTION
                # -----------------------------------------------------

                with st.container(key="topic_panel"):

                    render_html(
                        """
                        <div class="advisor-section-header">
                            <div>
                                <div class="advisor-panel-title">
                                    Topic Distribution
                                </div>

                                <div class="advisor-panel-subtitle">
                                    Share of inquiries by financial aid topic
                                </div>
                            </div>

                            <div class="advisor-view-all">
                                View all
                            </div>
                        </div>
                        """
                    )

                    if filtered_distribution.empty:
                        st.info(
                            "No topic distribution data is available."
                        )

                    else:
                        chart_column, legend_column = st.columns(
                            [1.0, 1.1],
                            gap="large",
                            vertical_alignment="center",
                        )

                        topic_colors = [
                            "#087342",
                            "#54AC79",
                            "#3FA8A0",
                            "#2689C8",
                            "#7051B5",
                            "#DA3D53",
                            "#E96724",
                            "#F4A11A",
                        ]

                        with chart_column:

                            donut_chart = (
                                alt.Chart(
                                    filtered_distribution
                                )
                                .mark_arc(
                                    innerRadius=72,
                                    outerRadius=124,
                                    stroke="#FFFFFF",
                                    strokeWidth=2,
                                )
                                .encode(
                                    theta=alt.Theta(
                                        "inquiry_count:Q",
                                        stack=True,
                                    ),

                                    color=alt.Color(
                                        "category:N",
                                        title=None,
                                        scale=alt.Scale(
                                            range=topic_colors
                                        ),
                                        legend=None,
                                    ),

                                    tooltip=[
                                        alt.Tooltip(
                                            "category:N",
                                            title="Topic",
                                        ),
                                        alt.Tooltip(
                                            "inquiry_count:Q",
                                            title="Inquiries",
                                            format=",",
                                        ),
                                    ],
                                )
                                .properties(
                                    height=330
                                )
                            )

                            st.altair_chart(
                                donut_chart,
                                use_container_width=True,
                            )

                        with legend_column:

                            sorted_distribution = (
                                filtered_distribution
                                .sort_values(
                                    "inquiry_count",
                                    ascending=False,
                                )
                                .reset_index(
                                    drop=True
                                )
                            )

                            distribution_total = max(
                                int(
                                    sorted_distribution[
                                        "inquiry_count"
                                    ].sum()
                                ),
                                1,
                            )

                            legend_html = """
                            <div class="topic-legend">
                                <div class="topic-legend-header">
                                    Topic
                                </div>

                                <div class="topic-legend-header topic-number">
                                    Inquiries
                                </div>

                                <div class="topic-legend-header topic-number">
                                    % of Total
                                </div>
                            """

                            for index, row in (
                                sorted_distribution.iterrows()
                            ):
                                count = int(
                                    row["inquiry_count"]
                                )

                                share = (
                                    count
                                    / distribution_total
                                    * 100
                                )

                                color = topic_colors[
                                    index
                                    % len(topic_colors)
                                ]

                                legend_html += f"""
                                <div class="topic-legend-cell topic-name">
                                    <span
                                        class="topic-dot"
                                        style="background:{color};">
                                    </span>
                                    {safe_text(row["category"])}
                                </div>

                                <div class="topic-legend-cell topic-number">
                                    {count:,}
                                </div>

                                <div class="topic-legend-cell topic-number">
                                    {share:.1f}%
                                </div>
                                """

                            legend_html += "</div>"

                            render_html(
                                legend_html
                            )

            # =========================================================
            # TRENDS
            # Inquiry Volume Over Time
            # =========================================================

            elif selected_section == "Trends":

                with st.container(key="volume_panel"):

                    title_column, interval_column = st.columns(
                        [5, 1],
                        vertical_alignment="center",
                    )

                    with title_column:

                        render_html(
                            """
                            <div class="advisor-panel-title">
                                Inquiry Volume Over Time
                            </div>

                            <div class="advisor-panel-subtitle">
                                Monthly student inquiry activity
                            </div>
                            """
                        )

                    with interval_column:

                        st.selectbox(
                            "Interval",
                            options=["Monthly"],
                            label_visibility="collapsed",
                            key="advisor_chart_interval",
                        )

                    render_html('<div style="height: 2rem;"></div>')

                    if filtered_trends.empty:

                        st.info(
                            "No inquiry trend data is available."
                        )

                    else:

                        chart_year = int(
                            filtered_trends[
                                "inquiry_date"
                            ]
                            .dt.year
                            .mode()
                            .iloc[0]
                        )

                        monthly_trends = (
                            filtered_trends
                            .assign(
                                month=lambda df: (
                                    df["inquiry_date"]
                                    .dt.to_period("M")
                                    .dt.to_timestamp()
                                )
                            )
                            .groupby(
                                "month",
                                as_index=False,
                            )["inquiry_count"]
                            .sum()
                        )

                        year_start = pd.Timestamp(
                            year=chart_year,
                            month=1,
                            day=1,
                        )

                        year_end = pd.Timestamp(
                            year=chart_year,
                            month=12,
                            day=31,
                        )

                        month_values = [
                            pd.Timestamp(
                                year=chart_year,
                                month=month,
                                day=1,
                            )
                            for month in range(1, 13)
                        ]

                        volume_chart = (
                            alt.Chart(
                                monthly_trends
                            )
                            .mark_line(
                                color="#168A58",
                                strokeWidth=2.1,
                            )
                            .encode(
                                x=alt.X(
                                    "month:T",
                                    title=None,
                                    scale=alt.Scale(
                                        domain=[
                                            year_start.isoformat(),
                                            year_end.isoformat(),
                                        ]
                                    ),
                                    axis=alt.Axis(
                                        values=month_values,
                                        format="%b",
                                        labelAngle=0,
                                        grid=False,
                                    ),
                                ),

                                y=alt.Y(
                                    "inquiry_count:Q",
                                    title=None,
                                    scale=alt.Scale(
                                        zero=True
                                    ),
                                    axis=alt.Axis(
                                        grid=True,
                                        tickCount=4,
                                    ),
                                ),

                                tooltip=[
                                    alt.Tooltip(
                                        "month:T",
                                        title="Month",
                                        format="%B %Y",
                                    ),
                                    alt.Tooltip(
                                        "inquiry_count:Q",
                                        title="Inquiries",
                                        format=",",
                                    ),
                                ],
                            )
                            .properties(
                                height=420
                            )
                        )

                        st.altair_chart(
                            volume_chart,
                            use_container_width=True,
                        )

            # =========================================================
            # INSIGHTS
            # Alerts & Opportunities
            # =========================================================

            elif selected_section == "Insights":

                with st.container(key="alerts_panel"):

                    render_html(
                        """
                        <div class="advisor-alerts-heading">
                            Alerts &amp; Opportunities
                        </div>
                        """
                    )

                    ranked_topics = (
                        filtered_distribution
                        .sort_values(
                            "inquiry_count",
                            ascending=False,
                        )
                        .copy()
                    )

                    top_topic_name = (
                        safe_text(
                            ranked_topics.iloc[0][
                                "category"
                            ]
                        )
                        if not ranked_topics.empty
                        else "Financial aid"
                    )

                    render_html(
                        f"""
                        <div class="advisor-alert-grid">

                            <!-- CARD 1 -->
                            <div class="advisor-alert-card">

                                <div class="advisor-alert-heading">
                                    <div class="advisor-alert-icon warning">
                                        {WARNING_ICON}
                                    </div>

                                    <div class="advisor-alert-title">
                                        High interest in {top_topic_name}
                                    </div>
                                </div>

                                <div class="advisor-alert-copy">
                                    This is currently one of the highest-volume
                                    student inquiry topics.
                                </div>

                                <div class="advisor-alert-link">
                                    Review support resources&nbsp;&nbsp;→
                                </div>

                            </div>


                            <!-- CARD 2 -->
                            <div class="advisor-alert-card">

                                <div class="advisor-alert-heading">
                                    <div class="advisor-alert-icon danger">
                                        {CLOCK_ICON}
                                    </div>

                                    <div class="advisor-alert-title">
                                        Refund timing questions
                                    </div>
                                </div>

                                <div class="advisor-alert-copy">
                                    Keep disbursement and refund timing guidance
                                    easy for students to find.
                                </div>

                                <div class="advisor-alert-link">
                                    View refund guidance&nbsp;&nbsp;→
                                </div>

                            </div>


                            <!-- CARD 3 -->
                            <div class="advisor-alert-card">

                                <div class="advisor-alert-heading">
                                    <div class="advisor-alert-icon info">
                                        {INFO_ICON}
                                    </div>

                                    <div class="advisor-alert-title">
                                        Verification reminders
                                    </div>
                                </div>

                                <div class="advisor-alert-copy">
                                    Remind students to review outstanding
                                    documentation and important deadlines.
                                </div>

                                <div class="advisor-alert-link">
                                    Review verification guidance&nbsp;&nbsp;→
                                </div>

                            </div>

                        </div>
                        """
                    )

            # =========================================================
            # ACTIONS
            # Quick Actions
            # =========================================================

            elif selected_section == "Actions":

                with st.container(key="actions_panel"):

                    render_html(
                        """
                        <div
                            class="advisor-panel-title"
                            style="margin-bottom:0.85rem;"
                        >
                            Quick Actions
                        </div>
                        """
                    )

                    render_html(
                        f"""
                        <div class="advisor-action-grid">

                            <div class="advisor-action-row">

                                <div class="advisor-action-heading">
                                    <div class="advisor-action-icon">
                                        {BOOK_ICON}
                                    </div>

                                    <div class="advisor-action-label">
                                        Search guidance library
                                    </div>
                                </div>

                                <div class="advisor-action-copy">
                                    Find guidance for common student questions.
                                </div>

                                <div class="advisor-action-arrow">Search Guidance →</div>
                            </div>

                            <div class="advisor-action-row">

                                <div class="advisor-action-heading">
                                    <div class="advisor-action-icon">
                                        {CHART_ICON}
                                    </div>

                                    <div class="advisor-action-label">
                                        View saved reports
                                    </div>
                                </div>

                                <div class="advisor-action-copy">
                                    Access saved advisor reports and exports.
                                </div>

                                <div class="advisor-action-arrow">View Reports →</div>
                            </div>

                            <div class="advisor-action-row">

                                <div class="advisor-action-heading">
                                    <div class="advisor-action-icon">
                                        {DOWNLOAD_ICON}
                                    </div>

                                    <div class="advisor-action-label">
                                        Download inquiry report
                                    </div>
                                </div>

                                <div class="advisor-action-copy">
                                    Export inquiry data for the selected period.
                                </div>

                                <div class="advisor-action-arrow">Download Report →</div>
                            </div>

                        </div>
                        """
                    )

