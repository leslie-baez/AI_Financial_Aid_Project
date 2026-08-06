"""Run automated end-to-end and robustness tests for AidPilot.

Outputs:
    07_Results/phase5_automated_test_results.csv
    07_Results/phase5_automated_test_summary.txt

Run from the project root:
    python 03_Python/testing/automated_system_tests.py
"""

from __future__ import annotations

import csv
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
STREAMLIT_APP_DIR = PROJECT_ROOT / "04_Streamlit_App"
TEST_CASES_FILE = Path(__file__).with_name("phase5_test_cases.csv")
RESULTS_DIR = PROJECT_ROOT / "07_Results"
RESULTS_FILE = RESULTS_DIR / "phase5_automated_test_results.csv"
SUMMARY_FILE = RESULTS_DIR / "phase5_automated_test_summary.txt"

if str(STREAMLIT_APP_DIR) not in sys.path:
    sys.path.insert(0, str(STREAMLIT_APP_DIR))

from utils.retrieval_service import HybridRetrievalService  # noqa: E402


@dataclass
class TestOutcome:
    test_id: str
    test_type: str
    question: str
    expected_category: str
    actual_category: str
    expected_document_id: str
    actual_document_id: str
    routing_method: str
    similarity_score: Optional[float]
    retrieval_time_seconds: Optional[float]
    completed_without_error: bool
    category_match: Optional[bool]
    document_match: Optional[bool]
    status: str
    error_message: str
    notes: str


def optional_match(expected: str, actual: str) -> Optional[bool]:
    """Compare values only when an expected value was supplied."""
    if not expected.strip():
        return None
    return expected.strip() == actual.strip()


def determine_status(
    completed_without_error: bool,
    category_match: Optional[bool],
    document_match: Optional[bool],
) -> str:
    """Assign PASS, PASS_WITH_OBSERVATION, or FAIL."""
    if not completed_without_error:
        return "FAIL"

    required_checks = [
        value for value in (category_match, document_match)
        if value is not None
    ]

    if all(required_checks):
        return "PASS"

    if not required_checks:
        return "PASS_WITH_OBSERVATION"

    return "FAIL"


def run_test(service: HybridRetrievalService, row: pd.Series) -> TestOutcome:
    """Execute one inquiry through the real AidPilot retrieval service."""
    test_id = str(row["test_id"])
    test_type = str(row["test_type"])
    question = str(row["question"])
    expected_category = str(row.get("expected_category", "") or "")
    expected_document_id = str(row.get("expected_document_id", "") or "")
    notes = str(row.get("notes", "") or "")

    try:
        result = service.retrieve(question)
        actual_category = str(result["category"])
        actual_document_id = str(result["document_id"])
        category_match = optional_match(expected_category, actual_category)
        document_match = optional_match(
            expected_document_id,
            actual_document_id,
        )
        status = determine_status(True, category_match, document_match)

        return TestOutcome(
            test_id=test_id,
            test_type=test_type,
            question=question,
            expected_category=expected_category,
            actual_category=actual_category,
            expected_document_id=expected_document_id,
            actual_document_id=actual_document_id,
            routing_method=str(result["routing_method"]),
            similarity_score=float(result["similarity_score"]),
            retrieval_time_seconds=float(result["retrieval_time_seconds"]),
            completed_without_error=True,
            category_match=category_match,
            document_match=document_match,
            status=status,
            error_message="",
            notes=notes,
        )
    except Exception as exc:  # Test harness must record failures, not stop early.
        return TestOutcome(
            test_id=test_id,
            test_type=test_type,
            question=question,
            expected_category=expected_category,
            actual_category="",
            expected_document_id=expected_document_id,
            actual_document_id="",
            routing_method="",
            similarity_score=None,
            retrieval_time_seconds=None,
            completed_without_error=False,
            category_match=None,
            document_match=None,
            status="FAIL",
            error_message=f"{type(exc).__name__}: {exc}",
            notes=notes,
        )


def bool_to_text(value: Optional[bool]) -> str:
    if value is None:
        return "Not specified"
    return "Yes" if value else "No"


def write_results(outcomes: list[TestOutcome]) -> pd.DataFrame:
    """Save detailed test results as a CSV."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    rows = []
    for outcome in outcomes:
        rows.append(
            {
                "Test_ID": outcome.test_id,
                "Test_Type": outcome.test_type,
                "Question": outcome.question,
                "Expected_Category": outcome.expected_category,
                "Actual_Category": outcome.actual_category,
                "Category_Match": bool_to_text(outcome.category_match),
                "Expected_Document_ID": outcome.expected_document_id,
                "Actual_Document_ID": outcome.actual_document_id,
                "Document_Match": bool_to_text(outcome.document_match),
                "Routing_Method": outcome.routing_method,
                "Similarity_Score": outcome.similarity_score,
                "Retrieval_Time_Seconds": outcome.retrieval_time_seconds,
                "Completed_Without_Error": (
                    "Yes" if outcome.completed_without_error else "No"
                ),
                "Status": outcome.status,
                "Error_Message": outcome.error_message,
                "Notes": outcome.notes,
            }
        )

    results_df = pd.DataFrame(rows)
    results_df.to_csv(RESULTS_FILE, index=False, quoting=csv.QUOTE_MINIMAL)
    return results_df


def write_summary(results_df: pd.DataFrame, elapsed_seconds: float) -> None:
    """Save a report-ready summary of the automated test run."""
    total = len(results_df)
    passed = int((results_df["Status"] == "PASS").sum())
    observations = int(
        (results_df["Status"] == "PASS_WITH_OBSERVATION").sum()
    )
    failed = int((results_df["Status"] == "FAIL").sum())
    completed = int(
        (results_df["Completed_Without_Error"] == "Yes").sum()
    )

    core = results_df[results_df["Test_Type"] == "core"]
    robustness = results_df[results_df["Test_Type"] == "robustness"]

    core_passed = int((core["Status"] == "PASS").sum())
    core_total = len(core)
    core_accuracy = (core_passed / core_total * 100) if core_total else 0.0

    robustness_completed = int(
        (robustness["Completed_Without_Error"] == "Yes").sum()
    )
    robustness_total = len(robustness)
    robustness_rate = (
        robustness_completed / robustness_total * 100
        if robustness_total else 0.0
    )

    numeric_times = pd.to_numeric(
        results_df["Retrieval_Time_Seconds"],
        errors="coerce",
    ).dropna()
    average_time = float(numeric_times.mean()) if not numeric_times.empty else 0.0
    maximum_time = float(numeric_times.max()) if not numeric_times.empty else 0.0

    summary = f"""AidPilot Phase 5 Automated Testing Summary

Execution Date: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}

OVERALL RESULTS
Total tests executed: {total}
Passed: {passed}
Passed with observation: {observations}
Failed: {failed}
Completed without runtime error: {completed} of {total}
Total suite execution time: {elapsed_seconds:.4f} seconds
Average retrieval time: {average_time:.4f} seconds
Maximum retrieval time: {maximum_time:.4f} seconds

CORE END-TO-END VALIDATION
Core tests: {core_total}
Core tests passed: {core_passed}
Core category-and-document accuracy: {core_accuracy:.2f}%

ROBUSTNESS VALIDATION
Robustness tests: {robustness_total}
Robustness tests completed without error: {robustness_completed}
Robustness completion rate: {robustness_rate:.2f}%

INTERPRETATION
The core tests evaluate whether AidPilot routes each inquiry to the expected
financial aid category and retrieves the expected knowledge-base document.
The robustness tests evaluate whether the backend completes without crashing
when questions contain vague language, typographical errors, mixed topics,
informal wording, or out-of-domain content.

LIMITATION
The current proof-of-concept knowledge base contains one primary document per
financial aid category. Therefore, a correct document match primarily confirms
category routing and successful retrieval. It does not yet represent difficult
ranking among multiple documents in the same category.

Detailed results: {RESULTS_FILE.relative_to(PROJECT_ROOT)}
"""

    SUMMARY_FILE.write_text(summary, encoding="utf-8")


def main() -> None:
    """Load AidPilot once, run all test cases, and save the evidence."""
    if not TEST_CASES_FILE.exists():
        raise FileNotFoundError(
            f"Test case file not found: {TEST_CASES_FILE}"
        )

    test_cases = pd.read_csv(TEST_CASES_FILE, keep_default_na=False)

    required_columns = {
        "test_id",
        "test_type",
        "question",
        "expected_category",
        "expected_document_id",
        "notes",
    }
    missing_columns = required_columns.difference(test_cases.columns)
    if missing_columns:
        raise ValueError(
            "Missing required test-case columns: "
            + ", ".join(sorted(missing_columns))
        )

    print("Loading AidPilot models and knowledge base...")
    suite_start = time.perf_counter()
    service = HybridRetrievalService()

    outcomes: list[TestOutcome] = []
    total_tests = len(test_cases)

    for index, row in test_cases.iterrows():
        outcome = run_test(service, row)
        outcomes.append(outcome)
        print(
            f"[{index + 1:02d}/{total_tests:02d}] "
            f"{outcome.test_id}: {outcome.status} "
            f"({outcome.actual_category or 'No category'})"
        )

    elapsed_seconds = time.perf_counter() - suite_start
    results_df = write_results(outcomes)
    write_summary(results_df, elapsed_seconds)

    failures = results_df[results_df["Status"] == "FAIL"]

    print("\nAutomated testing complete.")
    print(f"Detailed results: {RESULTS_FILE}")
    print(f"Summary: {SUMMARY_FILE}")
    print(
        f"Passed: {(results_df['Status'] == 'PASS').sum()} | "
        f"Observations: "
        f"{(results_df['Status'] == 'PASS_WITH_OBSERVATION').sum()} | "
        f"Failed: {len(failures)}"
    )

    if not failures.empty:
        print("\nReview these failed tests:")
        for _, failure in failures.iterrows():
            print(
                f"- {failure['Test_ID']}: expected "
                f"{failure['Expected_Category'] or 'no fixed category'}, "
                f"received {failure['Actual_Category'] or 'an error'}"
            )


if __name__ == "__main__":
    main()
