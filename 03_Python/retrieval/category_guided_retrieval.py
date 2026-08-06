"""Evaluate category-guided semantic retrieval."""

from pathlib import Path
import sqlite3
import time

import joblib
import numpy as np
import pandas as pd
try:
    from sentence_transformers import SentenceTransformer
except ImportError as error:
    raise ImportError(
        "Sentence Transformers is not installed. "
        "Run 'pip install -r requirements.txt' before running this script."
    ) from error


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = PROJECT_ROOT / "financial_aid_ai.db"
RESULTS_DIR = PROJECT_ROOT / "07_Results"

CLASSIFICATION_MODEL_FILE = (
    PROJECT_ROOT
    / "03_Python"
    / "classification"
    / "models"
    / "logistic_regression_model.joblib"
)

VECTORIZER_FILE = (
    PROJECT_ROOT
    / "03_Python"
    / "classification"
    / "models"
    / "tfidf_vectorizer.joblib"
)

RETRIEVAL_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


TEST_QUERIES = [
    {
        "query": "How do I submit the FAFSA and add my school?",
        "expected_category": "FAFSA",
    },
    {
        "query": "Why was I selected for verification and what documents do I need?",
        "expected_category": "Verification",
    },
    {
        "query": (
            "Can I keep receiving aid if I am not meeting "
            "satisfactory academic progress?"
        ),
        "expected_category": "SAP",
    },
    {
        "query": (
            "What do I need to do before receiving a federal student loan?"
        ),
        "expected_category": "Loans",
    },
    {
        "query": "Am I eligible for a Pell Grant and do I have to repay it?",
        "expected_category": "Grants",
    },
    {
        "query": (
            "Do I need to report an outside scholarship "
            "to my financial aid office?"
        ),
        "expected_category": "Scholarships",
    },
    {
        "query": (
            "When will my financial aid be applied to my tuition charges?"
        ),
        "expected_category": "Disbursement",
    },
    {
        "query": (
            "When will I receive the remaining money "
            "after my school charges are paid?"
        ),
        "expected_category": "Refunds",
    },
]


def load_documents() -> pd.DataFrame:
    """Load documents and category names from SQLite."""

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
        raise ValueError("No knowledge-base documents were found.")

    return documents


def main() -> None:
    """Classify each query, then retrieve within the predicted category."""

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading classification model...")
    classifier = joblib.load(CLASSIFICATION_MODEL_FILE)
    vectorizer = joblib.load(VECTORIZER_FILE)

    print("Loading semantic retrieval model...")
    retrieval_model = SentenceTransformer(RETRIEVAL_MODEL_NAME)

    documents = load_documents()

    print("Generating knowledge-base document embeddings...")
    document_embeddings = retrieval_model.encode(
        documents["content"].tolist(),
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    if len(document_embeddings) != len(documents):
        raise RuntimeError(
            "Embedding generation failed: the number of embeddings does not "
            "match the number of knowledge-base documents."
        )

    results = []

    print("Evaluating category-guided retrieval...")

    for test in TEST_QUERIES:
        query = test["query"]
        start_time = time.perf_counter()

        query_vector = vectorizer.transform([query])
        predicted_category = classifier.predict(query_vector)[0]

        candidate_indexes = documents.index[
            documents["category_name"] == predicted_category
        ].tolist()

        if not candidate_indexes:
            raise ValueError(
                f"No documents found for category: {predicted_category}"
            )

        query_embedding = retrieval_model.encode(
            [query],
            normalize_embeddings=True,
            show_progress_bar=False,
        )

        candidate_embeddings = document_embeddings[candidate_indexes]

        similarity_scores = np.dot(
            query_embedding,
            candidate_embeddings.T,
        )[0]

        best_candidate_position = int(np.argmax(similarity_scores))
        best_document_index = candidate_indexes[best_candidate_position]
        best_document = documents.loc[best_document_index]

        retrieval_time = time.perf_counter() - start_time

        correct = (
            predicted_category == test["expected_category"]
            and best_document["category_name"]
            == test["expected_category"]
        )

        results.append(
            {
                "query": query,
                "expected_category": test["expected_category"],
                "predicted_category": predicted_category,
                "retrieved_category": best_document["category_name"],
                "document_id": best_document["document_id"],
                "title": best_document["title"],
                "source": best_document["source"],
                "url": best_document["url"],
                "similarity_score": float(
                    similarity_scores[best_candidate_position]
                ),
                "retrieval_time_seconds": retrieval_time,
                "correct": correct,
            }
        )

    results_dataframe = pd.DataFrame(results)

    accuracy = float(results_dataframe["correct"].mean())
    average_similarity = float(
        results_dataframe["similarity_score"].mean()
    )
    average_time = float(
        results_dataframe["retrieval_time_seconds"].mean()
    )

    evaluation_file = (
        RESULTS_DIR
        / "category_guided_retrieval_evaluation.csv"
    )

    summary_file = (
        RESULTS_DIR
        / "category_guided_retrieval_summary.txt"
    )

    results_dataframe.to_csv(evaluation_file, index=False)

    summary_lines = [
        "PHASE 3 CATEGORY-GUIDED SEMANTIC RETRIEVAL RESULTS",
        "=" * 60,
        f"Classification model: TF-IDF Logistic Regression",
        f"Embedding model: {RETRIEVAL_MODEL_NAME}",
        f"Knowledge-base documents: {len(documents)}",
        f"Categories represented: {documents['category_name'].nunique()}",
        f"Test queries: {len(results_dataframe)}",
        f"Correct retrievals: {int(results_dataframe['correct'].sum())}",
        f"Retrieval accuracy: {accuracy:.4f}",
        f"Average similarity score: {average_similarity:.4f}",
        f"Average end-to-end time: {average_time:.6f} seconds",
        "",
        "RETRIEVAL TEST RESULTS",
    ]

    for row in results_dataframe.itertuples(index=False):
        summary_lines.extend(
            [
                "",
                f"Query: {row.query}",
                f"Expected category: {row.expected_category}",
                f"Predicted category: {row.predicted_category}",
                f"Retrieved category: {row.retrieved_category}",
                f"Document: {row.document_id} — {row.title}",
                f"Similarity score: {row.similarity_score:.4f}",
                f"Correct: {row.correct}",
            ]
        )

    summary_text = "\n".join(summary_lines)
    summary_file.write_text(summary_text, encoding="utf-8")

    print("\n" + summary_text)

    print("\n" + "=" * 60)
    print("FILES CREATED")
    print("=" * 60)
    print(evaluation_file)
    print(summary_file)

    if accuracy == 1.0:
        print("\nCategory-guided semantic retrieval validation passed.")
    else:
        print(
            "\nOne or more test queries still require correction."
        )


if __name__ == "__main__":
    main()
