"""Build, populate, and validate the AidPilot SQLite database.

The script recreates the project database from the CSV import files, assigns a
deterministic full-year 2026 timeline to the synthetic operational records, and
validates row counts, foreign keys, and monthly coverage.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "financial_aid_ai.db"
IMPORT_DIR = PROJECT_ROOT / "02_Database" / "Imports"
RANDOM_SEED = 2026
OPERATIONAL_YEAR = 2026


def load_csv(filename: str) -> pd.DataFrame:
    """Load one CSV file from the database import folder."""
    file_path = IMPORT_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"Missing import file: {file_path}")

    return pd.read_csv(file_path)


def build_daily_probabilities(year: int) -> tuple[pd.DatetimeIndex, np.ndarray]:
    """Create deterministic daily weights for one calendar year."""
    rng = np.random.default_rng(RANDOM_SEED)
    dates = pd.date_range(f"{year}-01-01", f"{year}-12-31", freq="D")

    monthly_weights = {
        1: 1.05,
        2: 0.90,
        3: 0.95,
        4: 0.85,
        5: 0.90,
        6: 1.10,
        7: 1.20,
        8: 1.45,
        9: 1.30,
        10: 1.00,
        11: 0.90,
        12: 0.80,
    }

    weights: list[float] = []

    for current_date in dates:
        weight = monthly_weights[current_date.month]
        weight *= 1.15 if current_date.weekday() < 5 else 0.55
        weight *= rng.uniform(0.82, 1.18)
        weights.append(weight)

    probabilities = np.array(weights, dtype=float)
    probabilities /= probabilities.sum()

    return dates, probabilities


def generate_timestamps(record_count: int) -> list[str]:
    """Generate sorted synthetic timestamps covering the full operational year."""
    rng = np.random.default_rng(RANDOM_SEED)
    dates, probabilities = build_daily_probabilities(OPERATIONAL_YEAR)

    chosen_indices = rng.choice(
        len(dates),
        size=record_count,
        replace=True,
        p=probabilities,
    )

    timestamps: list[datetime] = []
    hour_probabilities = np.array(
        [0.05, 0.08, 0.10, 0.11, 0.12, 0.12, 0.11, 0.10, 0.08, 0.06, 0.04, 0.03]
    )

    for index in chosen_indices:
        selected_day = dates[index].to_pydatetime()
        hour = int(rng.choice(np.arange(8, 20), p=hour_probabilities))
        minute = int(rng.integers(0, 60))
        second = int(rng.integers(0, 60))

        timestamps.append(
            selected_day.replace(
                hour=hour,
                minute=minute,
                second=second,
                microsecond=0,
            )
        )

    timestamps.sort()

    return [timestamp.strftime("%Y-%m-%d %H:%M:%S") for timestamp in timestamps]


def build_database() -> None:
    """Rebuild, populate, and validate the project SQLite database."""
    categories = load_csv("categories.csv")
    documents = load_csv("documents_for_mysql_import.csv")
    inquiries = load_csv("inquiries_for_mysql_import.csv")
    classification_results = load_csv(
        "classification_results_sample_for_mysql_import.csv"
    )
    operational_metrics = load_csv("operational_metrics_for_mysql_import.csv")

    operational_metrics["Processed_Timestamp"] = generate_timestamps(
        len(operational_metrics)
    )

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON;")
        cursor = connection.cursor()

        print("Rebuilding database tables...")

        cursor.executescript(
            """
            DROP TABLE IF EXISTS operational_metrics;
            DROP TABLE IF EXISTS classification_results;
            DROP TABLE IF EXISTS inquiries;
            DROP TABLE IF EXISTS documents;
            DROP TABLE IF EXISTS categories;

            CREATE TABLE categories (
                category_id INTEGER PRIMARY KEY,
                category_name TEXT NOT NULL UNIQUE,
                description TEXT
            );

            CREATE TABLE documents (
                document_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                category_id INTEGER NOT NULL,
                source TEXT,
                url TEXT,
                content TEXT,
                date_added TEXT,
                FOREIGN KEY (category_id)
                    REFERENCES categories(category_id)
            );

            CREATE TABLE inquiries (
                inquiry_id TEXT PRIMARY KEY,
                inquiry_text TEXT NOT NULL,
                category_id INTEGER NOT NULL,
                difficulty TEXT,
                intent_type TEXT,
                keywords TEXT,
                source TEXT,
                review_status TEXT,
                notes TEXT,
                FOREIGN KEY (category_id)
                    REFERENCES categories(category_id)
            );

            CREATE TABLE classification_results (
                result_id INTEGER PRIMARY KEY,
                inquiry_id TEXT NOT NULL,
                predicted_category_id INTEGER NOT NULL,
                confidence_score REAL,
                model_name TEXT,
                prediction_time_seconds REAL,
                prediction_timestamp TEXT,
                FOREIGN KEY (inquiry_id)
                    REFERENCES inquiries(inquiry_id),
                FOREIGN KEY (predicted_category_id)
                    REFERENCES categories(category_id)
            );

            CREATE TABLE operational_metrics (
                metric_id TEXT PRIMARY KEY,
                inquiry_id TEXT NOT NULL,
                processed_timestamp TEXT,
                actual_category_id INTEGER NOT NULL,
                predicted_category_id INTEGER NOT NULL,
                confidence_score REAL,
                response_time_seconds REAL,
                retrieved_document_id TEXT,
                successful INTEGER CHECK (successful IN (0, 1)),
                FOREIGN KEY (inquiry_id)
                    REFERENCES inquiries(inquiry_id),
                FOREIGN KEY (actual_category_id)
                    REFERENCES categories(category_id),
                FOREIGN KEY (predicted_category_id)
                    REFERENCES categories(category_id),
                FOREIGN KEY (retrieved_document_id)
                    REFERENCES documents(document_id)
            );

            CREATE INDEX idx_documents_category
                ON documents(category_id);

            CREATE INDEX idx_inquiries_category
                ON inquiries(category_id);

            CREATE INDEX idx_results_inquiry
                ON classification_results(inquiry_id);

            CREATE INDEX idx_results_category
                ON classification_results(predicted_category_id);

            CREATE INDEX idx_metrics_inquiry
                ON operational_metrics(inquiry_id);

            CREATE INDEX idx_metrics_timestamp
                ON operational_metrics(processed_timestamp);
            """
        )

        print("Importing categories...")
        cursor.executemany(
            """
            INSERT INTO categories (
                category_id,
                category_name,
                description
            )
            VALUES (?, ?, ?)
            """,
            categories[
                ["Category_ID", "Category_Name", "Description"]
            ].itertuples(index=False, name=None),
        )

        print("Importing documents...")
        cursor.executemany(
            """
            INSERT INTO documents (
                document_id,
                title,
                category_id,
                source,
                url,
                content,
                date_added
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            documents[
                [
                    "Document_ID",
                    "Title",
                    "Category_ID",
                    "Source",
                    "URL",
                    "Content",
                    "Date_Added",
                ]
            ].itertuples(index=False, name=None),
        )

        print("Importing inquiries...")
        cursor.executemany(
            """
            INSERT INTO inquiries (
                inquiry_id,
                inquiry_text,
                category_id,
                difficulty,
                intent_type,
                keywords,
                source,
                review_status,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            inquiries[
                [
                    "Inquiry_ID",
                    "Inquiry_Text",
                    "Category_ID",
                    "Difficulty",
                    "Intent_Type",
                    "Keywords",
                    "Source",
                    "Review_Status",
                    "Notes",
                ]
            ].itertuples(index=False, name=None),
        )

        print("Importing sample classification results...")
        cursor.executemany(
            """
            INSERT INTO classification_results (
                result_id,
                inquiry_id,
                predicted_category_id,
                confidence_score,
                model_name,
                prediction_time_seconds,
                prediction_timestamp
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            classification_results[
                [
                    "Result_ID",
                    "Inquiry_ID",
                    "Predicted_Category_ID",
                    "Confidence_Score",
                    "Model_Name",
                    "Prediction_Time_Seconds",
                    "Prediction_Timestamp",
                ]
            ].itertuples(index=False, name=None),
        )

        print("Importing operational metrics with full-year timestamps...")
        cursor.executemany(
            """
            INSERT INTO operational_metrics (
                metric_id,
                inquiry_id,
                processed_timestamp,
                actual_category_id,
                predicted_category_id,
                confidence_score,
                response_time_seconds,
                retrieved_document_id,
                successful
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            operational_metrics[
                [
                    "Metric_ID",
                    "Inquiry_ID",
                    "Processed_Timestamp",
                    "Actual_Category_ID",
                    "Predicted_Category_ID",
                    "Confidence_Score",
                    "Response_Time_Seconds",
                    "Retrieved_Document_ID",
                    "Successful",
                ]
            ].itertuples(index=False, name=None),
        )

        connection.commit()

        print("\n" + "=" * 60)
        print("DATABASE VALIDATION")
        print("=" * 60)

        expected_counts = {
            "categories": len(categories),
            "documents": len(documents),
            "inquiries": len(inquiries),
            "classification_results": len(classification_results),
            "operational_metrics": len(operational_metrics),
        }

        for table, expected_count in expected_counts.items():
            actual_count = cursor.execute(
                f'SELECT COUNT(*) FROM "{table}"'
            ).fetchone()[0]
            print(f"{table}: {actual_count:,} rows")

            if actual_count != expected_count:
                raise RuntimeError(
                    f"Validation failed for {table}: expected "
                    f"{expected_count:,}, found {actual_count:,}."
                )

        monthly_counts = pd.read_sql_query(
            """
            SELECT
                strftime('%m', processed_timestamp) AS month,
                COUNT(*) AS inquiry_count
            FROM operational_metrics
            WHERE strftime('%Y', processed_timestamp) = ?
            GROUP BY strftime('%m', processed_timestamp)
            ORDER BY month
            """,
            connection,
            params=(str(OPERATIONAL_YEAR),),
        )

        if len(monthly_counts) != 12:
            raise RuntimeError(
                "Validation failed: operational data does not cover all 12 months."
            )

        foreign_key_errors = cursor.execute("PRAGMA foreign_key_check;").fetchall()

        if foreign_key_errors:
            raise RuntimeError(
                f"Validation failed: {len(foreign_key_errors)} foreign-key "
                "error(s) detected."
            )

        timestamp_range = cursor.execute(
            """
            SELECT MIN(processed_timestamp), MAX(processed_timestamp)
            FROM operational_metrics
            """
        ).fetchone()

        print("Foreign-key errors: 0")
        print(f"Operational year coverage: {len(monthly_counts)} months")
        print(f"First timestamp: {timestamp_range[0]}")
        print(f"Last timestamp:  {timestamp_range[1]}")
        print("Database validation passed.")
        print(f"\nDatabase location: {DATABASE_PATH}")

    except Exception:
        connection.rollback()
        print("\nDatabase build failed. No partial changes were saved.")
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    build_database()
