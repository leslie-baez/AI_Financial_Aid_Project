"""Reusable hybrid semantic retrieval service for the Streamlit application."""

from pathlib import Path
import re
import sqlite3
import time

import joblib
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = PROJECT_ROOT / "financial_aid_ai.db"

CLASSIFICATION_MODEL_PATH = (
    PROJECT_ROOT
    / "03_Python"
    / "classification"
    / "models"
    / "logistic_regression_model.joblib"
)

VECTORIZER_PATH = (
    PROJECT_ROOT
    / "03_Python"
    / "classification"
    / "models"
    / "tfidf_vectorizer.joblib"
)

RETRIEVAL_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


# High-confidence rules are evaluated from top to bottom.
# Verification appears before FAFSA so phrases such as
# "confirm my FAFSA information" route to Verification rather than FAFSA.
HIGH_CONFIDENCE_RULES = [
    (
        "Verification",
        [
            r"\bverification\b",
            r"\bselected for verification\b",
            r"\bselected to verify\b",
            r"\bselected to be verified\b",
            r"\bverify my application\b",
            r"\bverify my financial aid\b",
            r"\bverify my fafsa\b",
            r"\bverify my information\b",
            r"\bverify my financial aid application\b",
            r"\bverification document\b",
            r"\bverification documents\b",
            r"\bsubmit verification documents\b",
            r"\bdocuments do i need to verify\b",
            r"\bdocuments needed to verify\b",
            r"\bdocuments required to verify\b",
            r"\binformation must be confirmed\b",
            r"\bconfirm my information\b",
            r"\bconfirm my fafsa information\b",
            r"\bfafsa information must be confirmed\b",
            r"\bfinancial aid information must be confirmed\b",
            r"\bapplication must be confirmed\b",
            r"\bverify\b",
        ],
    ),
    (
        "SAP",
        [
            r"\bsatisfactory academic progress\b",
            r"\bmaximum time ?frame\b",
            r"\bacademic probation\b",
            r"\bsap appeal\b",
            r"\bsap status\b",
        ],
    ),
    (
        "Scholarships",
        [
            r"\bscholarship\b",
            r"\bscholarships\b",
        ],
    ),
    (
        "Grants",
        [
            r"\bpell grant\b",
            r"\bfederal grant\b",
        ],
    ),
    (
        "Loans",
        [
            r"\bstudent loan\b",
            r"\bdirect loan\b",
            r"\bsubsidized loan\b",
            r"\bunsubsidized loan\b",
            r"\bpromissory note\b",
            r"\bentrance counseling\b",
        ],
    ),
    (
        "Refunds",
        [
            r"\brefund\b",
            r"\bcredit balance\b",
            r"\bremaining money\b",
            r"\bremaining funds\b",
            r"\bextra money\b",
        ],
    ),
    (
        "Disbursement",
        [
            r"\bdisbursement\b",
            r"\bdisburse\b",
            r"\bapplied to my tuition\b",
            r"\bapplied to tuition\b",
            r"\bcredited to my account\b",
        ],
    ),
    (
        "FAFSA",
        [
            r"\bfafsa\b",
            r"\bfree application for federal student aid\b",
        ],
    ),
]


class HybridRetrievalService:
    """Load project models and retrieve financial aid guidance."""

    def __init__(self) -> None:
        """Load the classifier, vectorizer, retrieval model, and documents."""

        self.classifier = joblib.load(CLASSIFICATION_MODEL_PATH)
        self.vectorizer = joblib.load(VECTORIZER_PATH)

        self.retrieval_model = SentenceTransformer(
            RETRIEVAL_MODEL_NAME
        )

        self.documents = self._load_documents()

        self.document_embeddings = self.retrieval_model.encode(
            self.documents["content"].tolist(),
            normalize_embeddings=True,
            show_progress_bar=False,
        )

    def _load_documents(self) -> pd.DataFrame:
        """Load financial aid documents from SQLite."""

        connection = sqlite3.connect(DATABASE_PATH)

        try:
            documents = pd.read_sql_query(
                """
                SELECT
                    d.document_id,
                    d.title,
                    d.category_id,
                    c.category_name,
                    d.source,
                    d.url,
                    d.content
                FROM documents AS d
                JOIN categories AS c
                    ON d.category_id = c.category_id
                ORDER BY d.document_id
                """,
                connection,
            )
        finally:
            connection.close()

        if documents.empty:
            raise ValueError(
                "No knowledge-base documents were found."
            )

        return documents

    def route_category(self, query: str) -> tuple[str, str]:
        """Choose a category using rules or the trained classifier."""

        normalized_query = re.sub(
            r"\s+",
            " ",
            query.lower().strip(),
        )

        for category, patterns in HIGH_CONFIDENCE_RULES:
            for pattern in patterns:
                if re.search(pattern, normalized_query):
                    return (
                        category,
                        "High-confidence domain rule",
                    )

        query_vector = self.vectorizer.transform([query])

        predicted_category = self.classifier.predict(
            query_vector
        )[0]

        return (
            predicted_category,
            "TF-IDF Logistic Regression",
        )

    def retrieve(self, query: str) -> dict:
        """Return the best matching document for a student inquiry."""

        if not query or not query.strip():
            raise ValueError(
                "A financial aid question is required."
            )

        start_time = time.perf_counter()

        selected_category, routing_method = self.route_category(
            query
        )

        candidate_indexes = self.documents.index[
            self.documents["category_name"] == selected_category
        ].tolist()

        if not candidate_indexes:
            raise ValueError(
                f"No document was found for category: "
                f"{selected_category}"
            )

        query_embedding = self.retrieval_model.encode(
            [query],
            normalize_embeddings=True,
            show_progress_bar=False,
        )

        candidate_embeddings = self.document_embeddings[
            candidate_indexes
        ]

        similarity_scores = np.dot(
            query_embedding,
            candidate_embeddings.T,
        )[0]

        best_position = int(np.argmax(similarity_scores))
        best_document_index = candidate_indexes[best_position]

        best_document = self.documents.loc[
            best_document_index
        ]

        elapsed_time = time.perf_counter() - start_time

        return {
            "category": selected_category,
            "routing_method": routing_method,
            "document_id": best_document["document_id"],
            "title": best_document["title"],
            "source": best_document["source"],
            "url": best_document["url"],
            "content": best_document["content"],
            "similarity_score": float(
                similarity_scores[best_position]
            ),
            "retrieval_time_seconds": elapsed_time,
        }