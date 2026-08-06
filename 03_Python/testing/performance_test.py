"""Performance validation for the AidPilot retrieval service."""

from __future__ import annotations

import statistics
import sys
import time
from pathlib import Path

import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parents[2]
STREAMLIT_APP_DIR = PROJECT_ROOT / "04_Streamlit_App"
RESULTS_DIR = PROJECT_ROOT / "07_Results"
RESULTS_FILE = RESULTS_DIR / "phase5_performance_test_summary.txt"

if str(STREAMLIT_APP_DIR) not in sys.path:
    sys.path.insert(0, str(STREAMLIT_APP_DIR))

from utils.retrieval_service import HybridRetrievalService


TEST_QUESTIONS = [
    "How do I complete the FAFSA?",
    "Why was I selected for verification?",
    "How do I submit a SAP appeal?",
    "What do I need to do before receiving a student loan?",
    "Am I eligible for a Pell Grant?",
    "Where can I apply for scholarships?",
    "When will my financial aid disburse?",
    "When will I receive my refund?",
]

ITERATIONS = 100


def main() -> None:
    """Run repeated retrieval requests and save performance metrics."""

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading AidPilot...")
    service = HybridRetrievalService()

    response_times: list[float] = []
    errors: list[str] = []

    print(f"Running {ITERATIONS} retrieval requests...")

    suite_start = time.perf_counter()

    for index in range(ITERATIONS):
        question = TEST_QUESTIONS[index % len(TEST_QUESTIONS)]

        request_start = time.perf_counter()

        try:
            service.retrieve(question)

            elapsed = time.perf_counter() - request_start
            response_times.append(elapsed)

        except Exception as exc:
            errors.append(
                f"Request {index + 1}: "
                f"{type(exc).__name__}: {exc}"
            )

    total_time = time.perf_counter() - suite_start

    successful = len(response_times)
    failed = len(errors)

    average_time = statistics.mean(response_times)
    median_time = statistics.median(response_times)
    p95_time = float(np.percentile(response_times, 95))
    maximum_time = max(response_times)

    summary = f"""AidPilot Phase 5 Performance Test

Total requests: {ITERATIONS}
Successful requests: {successful}
Failed requests: {failed}
Success rate: {(successful / ITERATIONS) * 100:.2f}%

Total execution time: {total_time:.4f} seconds
Average response time: {average_time:.4f} seconds
Median response time: {median_time:.4f} seconds
95th percentile response time: {p95_time:.4f} seconds
Maximum response time: {maximum_time:.4f} seconds
"""

    if errors:
        summary += "\nERRORS\n" + "\n".join(errors)

    RESULTS_FILE.write_text(summary, encoding="utf-8")

    print()
    print(summary)
    print(f"Saved to: {RESULTS_FILE}")


if __name__ == "__main__":
    main()