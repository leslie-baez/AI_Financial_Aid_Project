"""Unit tests for AidPilot's hybrid retrieval service."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
STREAMLIT_APP_DIR = PROJECT_ROOT / "04_Streamlit_App"

if str(STREAMLIT_APP_DIR) not in sys.path:
    sys.path.insert(0, str(STREAMLIT_APP_DIR))

from utils.retrieval_service import HybridRetrievalService


class TestHybridRetrievalService(unittest.TestCase):
    """Test core AidPilot routing and retrieval behavior."""

    @classmethod
    def setUpClass(cls) -> None:
        """Load the service once for the complete test suite."""
        cls.service = HybridRetrievalService()

    def assert_rule_category(
        self,
        question: str,
        expected_category: str,
    ) -> None:
        """Verify a question is routed by a domain rule."""
        category, method = self.service.route_category(question)

        self.assertEqual(category, expected_category)
        self.assertEqual(method, "High-confidence domain rule")

    def test_verification_rule(self) -> None:
        self.assert_rule_category(
            "Why was I selected for verification?",
            "Verification",
        )

    def test_sap_rule(self) -> None:
        self.assert_rule_category(
            "How do I submit a SAP appeal?",
            "SAP",
        )

    def test_scholarship_rule(self) -> None:
        self.assert_rule_category(
            "Where can I apply for scholarships?",
            "Scholarships",
        )

    def test_grant_rule(self) -> None:
        self.assert_rule_category(
            "Am I eligible for a Pell Grant?",
            "Grants",
        )

    def test_loan_rule(self) -> None:
        self.assert_rule_category(
            "How do I accept my student loan?",
            "Loans",
        )

    def test_refund_rule(self) -> None:
        self.assert_rule_category(
            "When will I receive my refund?",
            "Refunds",
        )

    def test_disbursement_rule(self) -> None:
        self.assert_rule_category(
            "When will my aid disburse?",
            "Disbursement",
        )

    def test_fafsa_rule(self) -> None:
        self.assert_rule_category(
            "How do I complete the FAFSA?",
            "FAFSA",
        )

    def test_routing_normalizes_input(self) -> None:
        category, method = self.service.route_category(
            "   WHEN WILL MY REFUND ARRIVE?   "
        )

        self.assertEqual(category, "Refunds")
        self.assertEqual(method, "High-confidence domain rule")

    def test_empty_question_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.service.retrieve("   ")

    def test_retrieval_result_fields(self) -> None:
        result = self.service.retrieve(
            "How do I complete the FAFSA?"
        )

        required_fields = {
            "category",
            "routing_method",
            "document_id",
            "title",
            "source",
            "url",
            "content",
            "similarity_score",
            "retrieval_time_seconds",
        }

        self.assertTrue(
            required_fields.issubset(result.keys())
        )

    def test_retrieval_matches_selected_category(self) -> None:
        result = self.service.retrieve(
            "When will I receive my refund?"
        )

        self.assertEqual(result["category"], "Refunds")
        self.assertEqual(result["document_id"], "DOC-008")


if __name__ == "__main__":
    unittest.main(verbosity=2)