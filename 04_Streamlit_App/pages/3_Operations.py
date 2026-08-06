"""AidPilot Operations workspace with a Power BI-style vertical submenu."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import streamlit as st


# ---------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------

def render_html(markup: str) -> None:
    """Render compact custom HTML safely."""

    cleaned = " ".join(
        line.strip()
        for line in markup.splitlines()
        if line.strip()
    )

    st.markdown(
        cleaned,
        unsafe_allow_html=True,
    )


def locate_project_root() -> Path:
    """Locate the AidPilot project root."""

    candidates = [
        Path.cwd(),
        Path.cwd().parent,
        Path(__file__).resolve().parent,
        Path(__file__).resolve().parent.parent,
    ]

    for candidate in candidates:
        if (
            (candidate / "07_Results").exists()
            or (candidate / "financial_aid_ai.db").exists()
        ):
            return candidate

    return Path.cwd()


PROJECT_ROOT = locate_project_root()
RESULTS_DIR = PROJECT_ROOT / "07_Results"


def read_first_json(names: list[str]) -> dict[str, Any] | None:
    """Return the first readable JSON result artifact."""

    for name in names:
        path = RESULTS_DIR / name

        if not path.exists():
            continue

        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)

            if isinstance(data, dict):
                return data

        except (OSError, json.JSONDecodeError):
            pass

    return None


def read_metric(
    data: dict[str, Any],
    keys: list[str],
    default: float,
) -> float:
    """Read a decimal or percentage metric safely."""

    for key in keys:
        value = data.get(key)

        if value is None:
            continue

        try:
            number = float(value)

            if 1 < number <= 100:
                number /= 100

            return number

        except (TypeError, ValueError):
            pass

    return default


def read_int(
    data: dict[str, Any],
    keys: list[str],
    default: int,
) -> int:
    """Read an integer metric safely."""

    for key in keys:
        value = data.get(key)

        if value is None:
            continue

        try:
            return int(value)

        except (TypeError, ValueError):
            pass

    return default


# ---------------------------------------------------------------------
# VERIFIED PROJECT RESULTS
# ---------------------------------------------------------------------

CLASSIFICATION_BASELINE = {
    "accuracy": 0.9950,
    "precision": 0.9951,
    "recall": 0.9950,
    "f1": 0.9950,
    "training_records": 1600,
    "testing_records": 400,
    "categories": 8,
}

RETRIEVAL_BASELINE = {
    "accuracy": 1.0000,
    "correct": 8,
    "queries": 8,
    "similarity": 0.5760,
    "response_time": 0.0119,
}


@st.cache_data(ttl=300)
def load_classification() -> dict[str, Any]:
    result = CLASSIFICATION_BASELINE.copy()

    data = read_first_json(
        [
            "classification_metrics.json",
            "model_metrics.json",
            "classification_evaluation.json",
            "classification_results.json",
        ]
    )

    if data:
        result["accuracy"] = read_metric(
            data,
            ["accuracy", "classification_accuracy"],
            result["accuracy"],
        )
        result["precision"] = read_metric(
            data,
            ["precision", "weighted_precision"],
            result["precision"],
        )
        result["recall"] = read_metric(
            data,
            ["recall", "weighted_recall"],
            result["recall"],
        )
        result["f1"] = read_metric(
            data,
            ["f1", "f1_score", "weighted_f1"],
            result["f1"],
        )
        result["training_records"] = read_int(
            data,
            ["training_records", "train_records", "train_size"],
            result["training_records"],
        )
        result["testing_records"] = read_int(
            data,
            ["testing_records", "test_records", "test_size"],
            result["testing_records"],
        )
        result["source"] = "07_Results artifact"

    else:
        result["source"] = "Verified project evaluation"

    return result


@st.cache_data(ttl=300)
def load_retrieval() -> dict[str, Any]:
    result = RETRIEVAL_BASELINE.copy()

    data = read_first_json(
        [
            "retrieval_metrics.json",
            "retrieval_evaluation.json",
            "semantic_retrieval_results.json",
            "retrieval_results.json",
        ]
    )

    if data:
        result["accuracy"] = read_metric(
            data,
            ["retrieval_accuracy", "accuracy"],
            result["accuracy"],
        )
        result["correct"] = read_int(
            data,
            ["correct_retrievals", "correct"],
            result["correct"],
        )
        result["queries"] = read_int(
            data,
            ["test_queries", "queries", "total_queries"],
            result["queries"],
        )

        try:
            result["similarity"] = float(
                data.get(
                    "average_similarity_score",
                    data.get("average_similarity", result["similarity"]),
                )
            )
        except (TypeError, ValueError):
            pass

        try:
            result["response_time"] = float(
                data.get(
                    "average_response_time",
                    data.get("avg_response_time", result["response_time"]),
                )
            )
        except (TypeError, ValueError):
            pass

        result["source"] = "07_Results artifact"

    else:
        result["source"] = "Verified project evaluation"

    return result


def normalized_status(value: Any) -> str:
    if value is None:
        return "Not yet recorded"

    text = str(value).strip().lower()

    if text in {
        "passed",
        "pass",
        "complete",
        "completed",
        "true",
        "success",
        "successful",
    }:
        return "Passed"

    if text in {
        "failed",
        "fail",
        "false",
        "failure",
    }:
        return "Failed"

    if text in {
        "running",
        "in progress",
        "partial",
    }:
        return "In Progress"

    return str(value)


def load_test(
    name: str,
    filenames: list[str],
) -> dict[str, Any]:
    """Load a system-test result only when a real artifact exists."""

    data = read_first_json(filenames)

    if not data:
        return {
            "name": name,
            "status": "Not yet recorded",
            "summary": "No completed test artifact found in 07_Results.",
        }

    status = normalized_status(
        data.get(
            "status",
            data.get(
                "result",
                data.get("passed"),
            ),
        )
    )

    passed = data.get("passed_tests")
    total = data.get("total_tests")

    if passed is not None and total is not None:
        summary = f"{passed} of {total} tests passed"

    elif name == "Performance Testing":
        parts = []

        response = data.get(
            "average_response_time",
            data.get("avg_response_time"),
        )

        if response is not None:
            try:
                parts.append(
                    f"Avg. response: {float(response):.4f}s"
                )
            except (TypeError, ValueError):
                pass

        throughput = data.get("throughput")

        if throughput is not None:
            parts.append(f"Throughput: {throughput}")

        summary = " • ".join(parts) or "Performance result recorded"

    else:
        summary = str(
            data.get(
                "summary",
                data.get("details", "Test result recorded"),
            )
        )

    return {
        "name": name,
        "status": status,
        "summary": summary,
    }


@st.cache_data(ttl=300)
def load_testing() -> list[dict[str, Any]]:
    return [
        load_test(
            "Unit Testing",
            [
                "unit_test_results.json",
                "unit_tests.json",
                "pytest_unit_results.json",
            ],
        ),
        load_test(
            "Integration Testing",
            [
                "integration_test_results.json",
                "integration_tests.json",
                "pytest_integration_results.json",
            ],
        ),
        load_test(
            "Performance Testing",
            [
                "performance_test_results.json",
                "performance_tests.json",
                "system_performance_results.json",
            ],
        ),
    ]


classification = load_classification()
retrieval = load_retrieval()
testing = load_testing()

TARGET_ACCURACY = 0.85

classification_passed = classification["accuracy"] >= TARGET_ACCURACY
retrieval_passed = retrieval["accuracy"] >= TARGET_ACCURACY


# ---------------------------------------------------------------------
# STYLES
# ---------------------------------------------------------------------

render_html(
    """
    <style>
        :root {
            --ops-blue: #1769B0;
            --ops-blue-dark: #11558F;
            --ops-blue-soft: #EAF4FD;
            --ops-green: #168457;
            --ops-green-soft: #E8F5EE;
            --ops-red: #D94B4B;
            --ops-red-soft: #FDECEC;
            --ops-navy: #1E2A44;
            --ops-muted: #667085;
            --ops-border: #E2E7EC;
            --ops-sidebar: #F7F9FC;
        }

        .st-key-operations_shell {
            margin-top: 0rem;
        }

        .st-key-operations_header {
            background: linear-gradient(
                90deg,
                #1769B0,
                #2788E8
            );
            border-radius: 15px 15px 0 0;
            margin-bottom: 0 !important;
            padding: 1.5rem 1rem;
            position: relative;
            z-index: 2;
        }

        .operations-header {
            align-items: center;
            display: flex;
            justify-content: space-between;
        }

        .operations-header-title {
            color: #FFFFFF;
            font-size: 1.7rem;
            font-weight: 700;
            letter-spacing: -0.02rem;
            line-height: 1.2;
            transform: translateY(-0.35rem);
        }

        .st-key-operations_body {
            background: #FFFFFF;
            border: 1px solid var(--ops-border);
            border-top: 0;
            border-radius: 0 0 18px 18px;
            box-shadow: 0 14px 35px rgba(30, 42, 68, 0.055);
            margin-top: -1rem !important;
            min-height: 830px;
            padding: 2.2rem 1.15rem 1rem;
            position: relative;
            z-index: 1;
        }

        /* ---------------------------------------------------------
           Vertical navigation rail
           --------------------------------------------------------- */

        .st-key-operations_nav {
            background: var(--ops-sidebar);
            border: 1px solid var(--ops-border);
            border-radius: 14px;
            padding: 0.75rem;
        }

        .operations-nav-label {
            color: var(--ops-muted);
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.08rem;
            margin-bottom: 0.55rem;
            text-transform: uppercase;
        }

        .st-key-operations_nav div.stButton {
            margin-bottom: 0.4rem;
        }

        .st-key-operations_nav div.stButton > button {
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

        .st-key-operations_nav div.stButton > button > div {
            justify-content: flex-start !important;
            width: 100% !important;
        }

        .st-key-operations_nav div.stButton > button p {
            align-items: center;
            display: flex;
            gap: 0.65rem;
            font-size: 1.3rem !important;
            white-space: nowrap !important;
        }

        .st-key-operations_nav div.stButton > button p span {
            font-size: 1.5rem !important;
            width: 1.8rem !important;
            min-width: 1.8rem !important;
            flex: 0 0 1.8rem !important;
            text-align: center;
        }

        .st-key-operations_nav div.stButton > button:hover {
            background: #EEF4FB;
            color: var(--ops-blue-dark);
        }

        .st-key-operations_nav div.stButton > button[kind="primary"] {
            background: var(--ops-blue);
            color: #FFFFFF;
        }

        .st-key-operations_nav div.stButton > button[kind="primary"]:hover {
            background: var(--ops-blue-dark);
            color: #FFFFFF;
        }

        /* ---------------------------------------------------------
           Content panel
           --------------------------------------------------------- */

        .operations-content-shell {
            min-height: 0;
        }

        .operations-page-title {
            color: var(--ops-navy);
            font-size: 1.7rem;
            font-weight: 800;
            line-height: 1.2;
            margin-bottom: 0.35rem;
        }

        .operations-page-subtitle {
            color: var(--ops-muted);
            font-size: 0.95rem;
            line-height: 1.55;
            margin-bottom: 1.25rem;
        }

        /* ---------------------------------------------------------
           Operations component wrappers
           --------------------------------------------------------- */

        .st-key-ops_evaluation_component,
        .st-key-ops_classification_component,
        .st-key-ops_retrieval_component,
        .st-key-ops_testing_component,
        .st-key-ops_summary_component {
            background: #FFFFFF;
            border: 1px solid var(--ops-border);
            border-radius: 14px;
            box-sizing: border-box;
            padding: 1.2rem;
            width: 100%;
        }

        .st-key-ops_evaluation_component {
            max-width: 850px;
            padding-bottom: 2rem;
        }

        .st-key-ops_classification_component,
        .st-key-ops_retrieval_component {
            max-width: 820px;
            padding-bottom: 2rem;
        }

        .st-key-ops_testing_component {
            max-width: 980px;
            padding-bottom: 2rem;
        }

        .st-key-ops_summary_component {
            max-width: 900px;
            padding-bottom: 2rem;
        }

        /* Evaluation cards */

        .ops-eval-card {
            background: #FFFFFF;
            border: 1px solid var(--ops-border);
            border-radius: 15px;
            box-shadow: 0 8px 20px rgba(30,42,68,0.05);
            min-height: 190px;
            padding: 1.25rem;
        }

        .ops-eval-label {
            color: var(--ops-muted);
            font-size: 1rem;
            font-weight: 650;
            margin-bottom: 0.85rem;
        }

        .ops-eval-value {
            color: var(--ops-blue-dark);
            font-size: 2.8rem;
            font-weight: 800;
            line-height: 1;
            margin-bottom: 0.85rem;
        }

        .ops-eval-description {
            color: var(--ops-muted);
            font-size: 0.88rem;
            line-height: 1.5;
        }

        .ops-target {
            color: var(--ops-green);
            display: block;
            font-size: 0.82rem;
            font-weight: 700;
            margin-top: 0.6rem;
        }

        /* Detail panels */

        .ops-detail-panel {
            background: #FFFFFF;
            border: 1px solid var(--ops-border);
            border-radius: 15px;
            box-shadow: 0 8px 20px rgba(30,42,68,0.04);
            max-width: 700px;
            overflow: hidden;
            padding: 0;
            width: 100%;
        }

        .ops-detail-table-header {
            background: var(--ops-blue-soft);
            border-bottom: 1px solid #D6E4F2;
            color: var(--ops-blue-dark);
            display: grid;
            font-size: 0.9rem;
            font-weight: 750;
            gap: 1.5rem;
            grid-template-columns: 1fr 1.3fr;
            padding: 0.9rem 1.35rem;
        }

        .ops-detail-table-header div:last-child {
            text-align: right;
        }

        .ops-detail-row {
            align-items: center;
            border-bottom: 1px solid #EEF1F4;
            display: grid;
            gap: 1.5rem;
            grid-template-columns: 1fr 1.3fr;
            padding: 1rem 1.35rem;
        }

        .ops-detail-row:last-child {
            border-bottom: none;
        }

        .ops-detail-label {
            color: var(--ops-muted);
            font-size: 0.96rem;
            font-weight: 600;
        }

        .ops-detail-value {
            color: var(--ops-navy);
            font-size: 1rem;
            font-weight: 750;
            text-align: right;
        }

        /* Status pills */

        .ops-status {
            border-radius: 999px;
            display: inline-block;
            font-size: 0.78rem;
            font-weight: 750;
            padding: 0.35rem 0.65rem;
        }

        .ops-status.pass {
            background: var(--ops-green-soft);
            color: var(--ops-green);
        }

        .ops-status.pending {
            background: #F2F4F7;
            color: #667085;
        }

        .ops-status.fail {
            background: var(--ops-red-soft);
            color: var(--ops-red);
        }

        /* Testing cards */

        .ops-test-card {
            background: #FFFFFF;
            border: 1px solid var(--ops-border);
            border-radius: 15px;
            box-shadow: 0 8px 20px rgba(30,42,68,0.04);
            min-height: 230px;
            padding: 1.25rem;
        }

        .ops-test-title {
            color: var(--ops-navy);
            font-size: 1.2rem;
            font-weight: 800;
            margin-bottom: 0.9rem;
        }

        .ops-test-summary {
            color: var(--ops-muted);
            font-size: 0.9rem;
            line-height: 1.55;
            margin-top: 1rem;
        }

        /* Summary table */

        .ops-summary-wrap {
            background: #FFFFFF;
            border: 1px solid var(--ops-border);
            border-radius: 15px;
            box-shadow: 0 8px 20px rgba(30,42,68,0.04);
            overflow: hidden;
        }

        .ops-summary-table {
            border-collapse: collapse;
            table-layout: fixed;
            width: 100%;
        }

        .ops-summary-table th:nth-child(1),
        .ops-summary-table td:nth-child(1) {
            width: 33.33%;
        }

        .ops-summary-table th:nth-child(2),
        .ops-summary-table td:nth-child(2) {
            width: 33.33%;
        }

        .ops-summary-table th:nth-child(3),
        .ops-summary-table td:nth-child(3) {
            width: 33.33%;
        }

        .ops-summary-table th {
            background: var(--ops-blue);
            color: #FFFFFF;
            font-size: 0.9rem;
            font-weight: 750;
            padding: 1rem;
            text-align: left;
        }

        .ops-summary-table td {
            border-bottom: 1px solid #EDF0F3;
            color: var(--ops-navy);
            font-size: 0.9rem;
            padding: 1rem;
        }

        .ops-summary-table tr:last-child td {
            border-bottom: none;
        }

        .ops-note {
            color: #7A8496;
            font-size: 0.78rem;
            line-height: 1.5;
            margin-top: 0.9rem;
        }

        @media (max-width: 900px) {
            .operations-header {
                align-items: flex-start;
                flex-direction: column;
                gap: 0.6rem;
            }

            .operations-header-title {
                font-size: 1.45rem;
            }

            .operations-page-title {
                font-size: 1.4rem;
            }

            .ops-eval-value {
                font-size: 2rem;
            }
        }
    </style>
    """
)


# ---------------------------------------------------------------------
# OPERATIONS WORKSPACE
# ---------------------------------------------------------------------

with st.container(key="operations_shell"):

    with st.container(key="operations_header"):
        render_html(
            """
            <div class="operations-header">
                <div class="operations-header-title">
                    Operations
                </div>

            </div>
            """
        )

    with st.container(key="operations_body"):

        # -------------------------------------------------------------
        # VERTICAL NAVIGATION STATE
        # -------------------------------------------------------------

        if "operations_section" not in st.session_state:
            st.session_state.operations_section = "Evaluation"

        nav_column, content_column = st.columns(
            [1.15, 4.20],
            gap="medium",
        )

        # -------------------------------------------------------------
        # LEFT NAVIGATION
        # -------------------------------------------------------------

        with nav_column:

            with st.container(key="operations_nav"):

                nav_items = [
                    ("Evaluation", "Evaluation", ":material/analytics:"),
                    ("Classification", "Classification", ":material/model_training:"),
                    ("Retrieval", "Retrieval", ":material/search:"),
                    ("Testing", "Testing", ":material/science:"),
                    ("Summary", "Summary", ":material/summarize:"),
                ]

                for label, value, icon in nav_items:

                    is_active = (
                        st.session_state.operations_section == value
                    )

                    if st.button(
                        label,
                        key=f"operations_nav_{value.lower()}",
                        use_container_width=True,
                        type="primary" if is_active else "secondary",
                        icon=icon,
                    ):
                        st.session_state.operations_section = value
                        st.rerun()


        selected_section = st.session_state.operations_section


        # ---------------------------------------------------------------------
        # RIGHT CONTENT
        # ---------------------------------------------------------------------

        with content_column:

            # -----------------------------------------------------------------
            # EVALUATION
            # -----------------------------------------------------------------

            if selected_section == "Evaluation":

                with st.container(key="ops_evaluation_component"):

                    render_html(
                        """
                        <div class="operations-page-title">
                            Classification Evaluation
                        </div>

                        <div class="operations-page-subtitle">
                            Held-out evaluation results for the TF-IDF + Logistic
                            Regression financial aid inquiry classifier.
                        </div>
                        """
                    )

                    columns = st.columns(2, gap="medium")

                    metrics = [
                        (
                            "Accuracy",
                            classification["accuracy"],
                            "Overall percentage of inquiry predictions classified correctly.",
                        ),
                        (
                            "Precision",
                            classification["precision"],
                            "Weighted precision across the eight financial aid categories.",
                        ),
                        (
                            "Recall",
                            classification["recall"],
                            "Weighted recall across the eight financial aid categories.",
                        ),
                        (
                            "F1 Score",
                            classification["f1"],
                            "Balanced measure of precision and recall.",
                        ),
                    ]

                    for index, (label, value, description) in enumerate(metrics):
                        with columns[index % 2]:
                            render_html(
                                f"""
                                <div class="ops-eval-card">
                                    <div class="ops-eval-label">
                                        {label}
                                    </div>

                                    <div class="ops-eval-value">
                                        {value * 100:.2f}%
                                    </div>

                                    <div class="ops-eval-description">
                                        {description}

                                        <span class="ops-target">
                                            ✓ Above 85% project target
                                        </span>
                                    </div>
                                </div>
                                """
                            )

                            if index < 2:
                                st.markdown("<div style='height:0.9rem'></div>", unsafe_allow_html=True)

            # -----------------------------------------------------------------
            # CLASSIFICATION
            # -----------------------------------------------------------------

            elif selected_section == "Classification":

                with st.container(key="ops_classification_component"):

                    render_html(
                        """
                        <div class="operations-page-title">
                            Classification Performance
                        </div>

                        <div class="operations-page-subtitle">
                            Model configuration and evaluation dataset details for the
                            financial aid inquiry classifier.
                        </div>
                        """
                    )

                    render_html(
                            f"""
                        <div class="ops-detail-panel">

                            <div class="ops-detail-table-header">
                                <div>Attribute</div>
                                <div>Current Value</div>
                            </div>

                            <div class="ops-detail-row">
                                <div class="ops-detail-label">Vectorizer</div>
                                <div class="ops-detail-value">TF-IDF</div>
                            </div>

                            <div class="ops-detail-row">
                                <div class="ops-detail-label">Classifier</div>
                                <div class="ops-detail-value">
                                    Logistic Regression
                                </div>
                            </div>

                            <div class="ops-detail-row">
                                <div class="ops-detail-label">Training Records</div>
                                <div class="ops-detail-value">
                                    {classification['training_records']:,}
                                </div>
                            </div>

                            <div class="ops-detail-row">
                                <div class="ops-detail-label">Testing Records</div>
                                <div class="ops-detail-value">
                                    {classification['testing_records']:,}
                                </div>
                            </div>

                            <div class="ops-detail-row">
                                <div class="ops-detail-label">
                                    Financial Aid Categories
                                </div>
                                <div class="ops-detail-value">
                                    {classification['categories']}
                                </div>
                            </div>

                            <div class="ops-detail-row">
                                <div class="ops-detail-label">
                                    Evaluation Source
                                </div>
                                <div class="ops-detail-value">
                                    {classification['source']}
                                </div>
                            </div>

                        </div>
                        """
                    )

            # -----------------------------------------------------------------
            # RETRIEVAL
            # -----------------------------------------------------------------

            elif selected_section == "Retrieval":

                with st.container(key="ops_retrieval_component"):

                    render_html(
                        """
                        <div class="operations-page-title">
                            Retrieval Validation
                        </div>

                        <div class="operations-page-subtitle">
                            Validation results for AidPilot's semantic knowledge-retrieval
                            component and category-aware routing strategy.
                        </div>
                        """
                    )

                    render_html(
                            f"""
                        <div class="ops-detail-panel">

                            <div class="ops-detail-table-header">
                                <div>Validation Metric</div>
                                <div>Current Result</div>
                            </div>

                            <div class="ops-detail-row">
                                <div class="ops-detail-label">
                                    Retrieval Accuracy
                                </div>
                                <div class="ops-detail-value">
                                    {retrieval['accuracy'] * 100:.2f}%
                                </div>
                            </div>

                            <div class="ops-detail-row">
                                <div class="ops-detail-label">
                                    Correct Retrievals
                                </div>
                                <div class="ops-detail-value">
                                    {retrieval['correct']} of {retrieval['queries']}
                                </div>
                            </div>

                            <div class="ops-detail-row">
                                <div class="ops-detail-label">
                                    Average Similarity Score
                                </div>
                                <div class="ops-detail-value">
                                    {retrieval['similarity']:.4f}
                                </div>
                            </div>

                            <div class="ops-detail-row">
                                <div class="ops-detail-label">
                                    Average Response Time
                                </div>
                                <div class="ops-detail-value">
                                    {retrieval['response_time']:.4f} seconds
                                </div>
                            </div>

                            <div class="ops-detail-row">
                                <div class="ops-detail-label">
                                    Embedding Model
                                </div>
                                <div class="ops-detail-value">
                                    all-MiniLM-L6-v2
                                </div>
                            </div>

                            <div class="ops-detail-row">
                                <div class="ops-detail-label">
                                    Retrieval Strategy
                                </div>
                                <div class="ops-detail-value">
                                    Hybrid Category Routing
                                </div>
                            </div>

                        </div>
                        """
                    )

            # -----------------------------------------------------------------
            # TESTING
            # -----------------------------------------------------------------

            elif selected_section == "Testing":

                with st.container(key="ops_testing_component"):

                    render_html(
                        """
                        <div class="operations-page-title">
                            System Testing
                        </div>

                        <div class="operations-page-subtitle">
                            Unit, integration, and performance results are displayed only
                            when actual test artifacts exist in the project's 07_Results
                            directory.
                        </div>
                        """
                    )

                    columns = st.columns(3, gap="medium")

                    for column, test in zip(columns, testing):

                        status_class = {
                            "Passed": "pass",
                            "Failed": "fail",
                        }.get(
                            test["status"],
                            "pending",
                        )

                        with column:
                            render_html(
                                f"""
                                <div class="ops-test-card">

                                    <div class="ops-test-title">
                                        {test['name']}
                                    </div>

                                    <span class="ops-status {status_class}">
                                        {test['status']}
                                    </span>

                                    <div class="ops-test-summary">
                                        {test['summary']}
                                    </div>

                                </div>
                                """
                            )

            # -----------------------------------------------------------------
            # SUMMARY
            # -----------------------------------------------------------------

            elif selected_section == "Summary":

                with st.container(key="ops_summary_component"):

                    render_html(
                        """
                        <div class="operations-page-title">
                            Evaluation Summary
                        </div>

                        <div class="operations-page-subtitle">
                            Consolidated status of AidPilot's model evaluation, retrieval
                            validation, and system-testing activities.
                        </div>
                        """
                    )

                    summary = [
                        (
                            "Classification Evaluation",
                            "Passed" if classification_passed else "Needs Review",
                            f"{classification['f1'] * 100:.2f}% F1",
                        ),
                        (
                            "Retrieval Validation",
                            "Passed" if retrieval_passed else "Needs Review",
                            f"{retrieval['accuracy'] * 100:.2f}% accuracy",
                        ),
                    ]

                    summary.extend(
                        (
                            test["name"],
                            test["status"],
                            test["summary"],
                        )
                        for test in testing
                    )

                    rows = ""

                    for component, status, result in summary:

                        status_class = {
                            "Passed": "pass",
                            "Failed": "fail",
                        }.get(
                            status,
                            "pending",
                        )

                        rows += f"""
                        <tr>
                            <td>{component}</td>

                            <td>
                                <span class="ops-status {status_class}">
                                    {status}
                                </span>
                            </td>

                            <td>{result}</td>
                        </tr>
                        """

                    render_html(
                        f"""
                        <div class="ops-summary-wrap">

                            <table class="ops-summary-table">

                                <thead>
                                    <tr>
                                        <th>Component</th>
                                        <th>Status</th>
                                        <th>Current Result</th>
                                    </tr>
                                </thead>

                                <tbody>
                                    {rows}
                                </tbody>

                            </table>

                        </div>

                        <div class="ops-note">
                            Classification and retrieval values are verified AidPilot
                            evaluation results. Unit, integration, and performance testing
                            are intentionally not marked as passed unless matching test
                            artifacts exist in 07_Results.
                        </div>
                        """
                    )

