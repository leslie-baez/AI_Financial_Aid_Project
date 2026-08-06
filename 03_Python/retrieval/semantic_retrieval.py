"""Create and evaluate semantic search for the financial aid knowledge base."""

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
MODEL_DIR = PROJECT_ROOT / "03_Python" / "retrieval" / "models"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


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
        "query": "Can I keep receiving aid if I am not meeting satisfactory academic progress?",
        "expected_category": "SAP",
    },
    {
        "query": "What do I need to do before receiving a federal student loan?",
        "expected_category": "Loans",
    },
    {
        "query": "Am I eligible for a Pell Grant and do I have to repay it?",
        "expected_category": "Grants",
    },
    {
        "query": "Do I need to report an outside scholarship to my financial aid office?",
        "expected_category": "Scholarships",
    },
    {
        "query": "When will my financial aid be applied to my tuition charges?",
        "expected_category": "Disbursement",
    },
    {
        "query": "When will I receive the remaining money after my school charges are paid?",
        "expected_category": "Refunds",
    },
]


def load_documents() -> pd.DataFrame:
    """Load knowledge-base documents and category labels from SQLite."""

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        query = """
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
        """

        documents = pd.read_sql_query(query, connection)

    finally:
        connection.close()

    if documents.empty:
        raise ValueError("No knowledge-base documents were found.")

    if documents["content"].isnull().any():
        raise ValueError("One or more documents have missing content.")

    return documents


def retrieve_document(
    query: str,
    model: SentenceTransformer,
    document_embeddings: np.ndarray,
    documents: pd.DataFrame,
) -> dict:
    """Return the most semantically similar knowledge-base document."""

    start_time = time.perf_counter()

    query_embedding = model.encode(
        [query],
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    similarity_scores = np.dot(
        query_embedding,
        document_embeddings.T,
    )[0]

    best_index = int(np.argmax(similarity_scores))
    elapsed_time = time.perf_counter() - start_time

    result = documents.iloc[best_index]

    return {
        "query": query,
        "document_id": result["document_id"],
        "title": result["title"],
        "category_name": result["category_name"],
        "source": result["source"],
        "url": result["url"],
        "similarity_score": float(similarity_scores[best_index]),
        "retrieval_time_seconds": elapsed_time,
    }


def main() -> None:
    """Generate document embeddings and evaluate semantic retrieval."""

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading knowledge-base documents from SQLite...")
    documents = load_documents()

    print(f"Loading semantic model: {MODEL_NAME}")
    model = SentenceTransformer(MODEL_NAME)

    print("Generating document embeddings...")

    document_embeddings = model.encode(
        documents["content"].tolist(),
        normalize_embeddings=True,
        show_progress_bar=True,
    )

    if len(document_embeddings) != len(documents):
        raise RuntimeError(
            "Embedding generation failed: the number of embeddings does not "
            "match the number of knowledge-base documents."
        )

    embeddings_file = MODEL_DIR / "knowledge_base_embeddings.npy"
    metadata_file = MODEL_DIR / "knowledge_base_embedding_metadata.csv"
    model_info_file = MODEL_DIR / "semantic_model_info.joblib"

    np.save(embeddings_file, document_embeddings)

    documents[
        [
            "document_id",
            "title",
            "category_id",
            "category_name",
            "source",
            "url",
        ]
    ].to_csv(metadata_file, index=False)

    joblib.dump(
        {
            "model_name": MODEL_NAME,
            "document_count": len(documents),
            "embedding_dimensions": document_embeddings.shape[1],
        },
        model_info_file,
    )

    print("Evaluating retrieval with eight category-based questions...")

    results = []

    for test in TEST_QUERIES:
        retrieved = retrieve_document(
            query=test["query"],
            model=model,
            document_embeddings=document_embeddings,
            documents=documents,
        )

        retrieved["expected_category"] = test["expected_category"]
        retrieved["correct"] = (
            retrieved["category_name"]
            == test["expected_category"]
        )

        results.append(retrieved)

    results_dataframe = pd.DataFrame(results)

    accuracy = float(results_dataframe["correct"].mean())
    average_similarity = float(
        results_dataframe["similarity_score"].mean()
    )
    average_retrieval_time = float(
        results_dataframe["retrieval_time_seconds"].mean()
    )

    evaluation_file = RESULTS_DIR / "semantic_retrieval_evaluation.csv"
    summary_file = RESULTS_DIR / "semantic_retrieval_summary.txt"

    results_dataframe.to_csv(evaluation_file, index=False)

    summary_lines = [
        "PHASE 3 SEMANTIC RETRIEVAL RESULTS",
        "=" * 60,
        f"Embedding model: {MODEL_NAME}",
        f"Knowledge-base documents: {len(documents)}",
        f"Categories represented: {documents['category_name'].nunique()}",
        f"Embedding dimensions: {document_embeddings.shape[1]}",
        f"Test queries: {len(results_dataframe)}",
        f"Correct retrievals: {int(results_dataframe['correct'].sum())}",
        f"Retrieval accuracy: {accuracy:.4f}",
        f"Average similarity score: {average_similarity:.4f}",
        (
            "Average retrieval time: "
            f"{average_retrieval_time:.6f} seconds"
        ),
        "",
        "RETRIEVAL TEST RESULTS",
    ]

    for row in results_dataframe.itertuples(index=False):
        summary_lines.extend(
            [
                "",
                f"Query: {row.query}",
                f"Expected category: {row.expected_category}",
                f"Retrieved category: {row.category_name}",
                f"Retrieved document: {row.document_id} — {row.title}",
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
    print(embeddings_file)
    print(metadata_file)
    print(model_info_file)
    print(evaluation_file)
    print(summary_file)

    if accuracy == 1.0:
        print("\nSemantic retrieval validation passed.")
    else:
        print(
            "\nSemantic retrieval completed, but one or more test "
            "queries require review."
        )


if __name__ == "__main__":
    main()
