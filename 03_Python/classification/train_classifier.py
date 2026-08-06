"""Train and evaluate the financial aid inquiry classification model."""

from pathlib import Path
import time
import sqlite3

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)

import matplotlib.pyplot as plt
from sklearn.metrics import ConfusionMatrixDisplay

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = (
    PROJECT_ROOT
    / "01_Datasets"
    / "FinancialAid"
    / "Processed"
)

RESULTS_DIR = PROJECT_ROOT / "07_Results"
MODEL_DIR = PROJECT_ROOT / "03_Python" / "classification" / "models"
DATABASE_PATH = PROJECT_ROOT / "financial_aid_ai.db"

TRAIN_FILE = DATA_DIR / "financial_aid_inquiries_train.csv"
TEST_FILE = DATA_DIR / "financial_aid_inquiries_test.csv"


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading training and testing datasets...")

    train_data = pd.read_csv(TRAIN_FILE)
    test_data = pd.read_csv(TEST_FILE)

    text_column = "Cleaned_Inquiry_Text"
    target_column = "Category"

    x_train = train_data[text_column]
    y_train = train_data[target_column]
    x_test = test_data[text_column]
    y_test = test_data[target_column]

    print("Creating TF-IDF features...")

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.95,
        sublinear_tf=True,
    )

    x_train_vectors = vectorizer.fit_transform(x_train)
    x_test_vectors = vectorizer.transform(x_test)

    print("Training Logistic Regression classifier...")

    model = LogisticRegression(
        max_iter=2000,
        random_state=42,
        class_weight="balanced",
    )

    training_start = time.perf_counter()
    model.fit(x_train_vectors, y_train)
    training_time = time.perf_counter() - training_start

    prediction_start = time.perf_counter()
    predictions = model.predict(x_test_vectors)
    probabilities = model.predict_proba(x_test_vectors)
    prediction_time = time.perf_counter() - prediction_start

    confidence_scores = probabilities.max(axis=1)

    accuracy = accuracy_score(y_test, predictions)

    precision, recall, f1, _ = precision_recall_fscore_support(
        y_test,
        predictions,
        average="weighted",
        zero_division=0,
    )

    report = classification_report(
        y_test,
        predictions,
        digits=4,
        zero_division=0,
    )

    labels = sorted(y_test.unique())
    matrix = confusion_matrix(y_test, predictions, labels=labels)
    
    screenshots_dir = PROJECT_ROOT / "06_Screenshots"
    screenshots_dir.mkdir(parents=True, exist_ok=True)

    figure, axis = plt.subplots(figsize=(10, 8))

    display = ConfusionMatrixDisplay(
        confusion_matrix=matrix,
        display_labels=labels,
    )

    display.plot(
        ax=axis,
        cmap="Blues",
        values_format="d",
        colorbar=False,
    )

    axis.set_title("Confusion Matrix for Financial Aid Inquiry Classification")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    confusion_image_file = screenshots_dir / "Confusion_Matrix.png"
    plt.savefig(confusion_image_file, dpi=300, bbox_inches="tight")
    plt.close()

    metrics = {
        "Accuracy": accuracy * 100,
        "Precision": precision * 100,
        "Recall": recall * 100,
        "F1 Score": f1 * 100,
    }

    plt.figure(figsize=(8, 5))
    bars = plt.bar(metrics.keys(), metrics.values())

    plt.title("Classification Performance Metrics")
    plt.ylabel("Score (%)")
    plt.ylim(0, 100)

    for bar, value in zip(bars, metrics.values()):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            value - 2,
            f"{value:.2f}%",
            ha="center",
            va="top",
        )

    plt.tight_layout()

    performance_file = (
        screenshots_dir / "Classification_Performance.png"
    )

    plt.savefig(
        performance_file,
        dpi=300,
        bbox_inches="tight",
    )
    plt.close()   

    metrics_file = RESULTS_DIR / "classification_metrics.txt"
    report_file = RESULTS_DIR / "classification_report.txt"
    confusion_file = RESULTS_DIR / "confusion_matrix.csv"
    predictions_file = RESULTS_DIR / "classification_predictions.csv"
    model_file = MODEL_DIR / "logistic_regression_model.joblib"
    vectorizer_file = MODEL_DIR / "tfidf_vectorizer.joblib"

    metrics_text = "\n".join(
        [
            "PHASE 3 CLASSIFICATION RESULTS",
            "=" * 60,
            f"Training records: {len(train_data):,}",
            f"Testing records: {len(test_data):,}",
            f"TF-IDF features: {x_train_vectors.shape[1]:,}",
            f"Training time: {training_time:.4f} seconds",
            f"Prediction time: {prediction_time:.4f} seconds",
            f"Average prediction time: {prediction_time / len(test_data):.6f} seconds",
            "",
            f"Accuracy: {accuracy:.4f}",
            f"Weighted Precision: {precision:.4f}",
            f"Weighted Recall: {recall:.4f}",
            f"Weighted F1 Score: {f1:.4f}",
        ]
    )

    metrics_file.write_text(metrics_text, encoding="utf-8")
    report_file.write_text(report, encoding="utf-8")

    confusion_dataframe = pd.DataFrame(
        matrix,
        index=[f"Actual_{label}" for label in labels],
        columns=[f"Predicted_{label}" for label in labels],
    )
    confusion_dataframe.to_csv(confusion_file)

    output_predictions = test_data[
        ["Inquiry_ID", "Inquiry_Text", "Category"]
    ].copy()

    output_predictions["Predicted_Category"] = predictions
    output_predictions["Confidence_Score"] = confidence_scores
    output_predictions["Correct"] = (
        output_predictions["Category"]
        == output_predictions["Predicted_Category"]
    )

    output_predictions.to_csv(predictions_file, index=False)

    joblib.dump(model, model_file)
    joblib.dump(vectorizer, vectorizer_file)

    connection = sqlite3.connect(DATABASE_PATH)

    category_lookup = {
        row["category_name"]: row["category_id"]
        for _, row in pd.read_sql_query(
            "SELECT category_id, category_name FROM categories",
            connection,
        ).iterrows()
    }

    try:
        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM classification_results "
            "WHERE model_name = ?",
            ("TF-IDF Logistic Regression",),
        )

        result_rows = []

        for row_number, row in output_predictions.iterrows():
            predicted_category_id = category_lookup[
                row["Predicted_Category"]
            ]

            result_rows.append(
                (
                    row["Inquiry_ID"],
                    predicted_category_id,
                    float(row["Confidence_Score"]),
                    "TF-IDF Logistic Regression",
                    float(prediction_time / len(test_data)),
                    pd.Timestamp.now().isoformat(),
                )
            )

        cursor.executemany(
            """
            INSERT INTO classification_results (
                inquiry_id,
                predicted_category_id,
                confidence_score,
                model_name,
                prediction_time_seconds,
                prediction_timestamp
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            result_rows,
        )

        connection.commit()

    finally:
        connection.close()

    print("\n" + metrics_text)

    print("\n" + "=" * 60)
    print("CLASSIFICATION REPORT")
    print("=" * 60)
    print(report)

    print("\n" + "=" * 60)
    print("FILES CREATED")
    print("=" * 60)
    print(metrics_file)
    print(report_file)
    print(confusion_file)
    print(predictions_file)
    print(model_file)
    print(vectorizer_file)

    print("\nClassification model completed successfully.")


if __name__ == "__main__":
    main()
