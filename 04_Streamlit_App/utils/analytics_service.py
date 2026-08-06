"""Database queries for the Operational Analytics Dashboard."""

from pathlib import Path
import sqlite3
from typing import Any

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_FILE = PROJECT_ROOT / "financial_aid_ai.db"


def _get_connection() -> sqlite3.Connection:
    """Create and return a connection to the project SQLite database."""

    if not DATABASE_FILE.exists():
        raise FileNotFoundError(
            f"Database file was not found at: {DATABASE_FILE}"
        )

    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    return connection


def _read_query(
    query: str,
    parameters: tuple[Any, ...] = (),
) -> pd.DataFrame:
    """Run a SQL query and return the results as a DataFrame."""

    connection = _get_connection()

    try:
        return pd.read_sql_query(
            query,
            connection,
            params=parameters,
        )
    finally:
        connection.close()


def get_dashboard_summary() -> dict[str, float | int]:
    """Return top-level operational dashboard KPI values."""

    connection = _get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                COUNT(*) AS total_inquiries,
                COALESCE(AVG(confidence_score), 0) AS average_confidence,
                COALESCE(AVG(response_time_seconds), 0)
                    AS average_response_time,
                COALESCE(AVG(successful), 0)
                    AS retrieval_success_rate,
                COALESCE(
                    AVG(
                        CASE
                            WHEN actual_category_id = predicted_category_id
                            THEN 1.0
                            ELSE 0.0
                        END
                    ),
                    0
                ) AS prediction_accuracy
            FROM operational_metrics
            """
        )

        row = cursor.fetchone()

        return {
            "total_inquiries": int(row["total_inquiries"] or 0),
            "average_confidence": float(
                row["average_confidence"] or 0.0
            ),
            "average_response_time": float(
                row["average_response_time"] or 0.0
            ),
            "retrieval_success_rate": float(
                row["retrieval_success_rate"] or 0.0
            ),
            "prediction_accuracy": float(
                row["prediction_accuracy"] or 0.0
            ),
        }

    finally:
        connection.close()


def get_category_distribution() -> pd.DataFrame:
    """Return operational inquiry totals by actual category."""

    query = """
        SELECT
            c.category_name AS category,
            COUNT(*) AS inquiry_count
        FROM operational_metrics AS om
        JOIN categories AS c
            ON om.actual_category_id = c.category_id
        GROUP BY
            c.category_id,
            c.category_name
        ORDER BY
            inquiry_count DESC,
            c.category_name
    """

    return _read_query(query)


def get_response_time_by_category() -> pd.DataFrame:
    """Return average response time by actual category."""

    query = """
        SELECT
            c.category_name AS category,
            ROUND(
                AVG(om.response_time_seconds),
                3
            ) AS average_response_time
        FROM operational_metrics AS om
        JOIN categories AS c
            ON om.actual_category_id = c.category_id
        GROUP BY
            c.category_id,
            c.category_name
        ORDER BY
            average_response_time DESC,
            c.category_name
    """

    return _read_query(query)


def get_inquiry_trends() -> pd.DataFrame:
    """Return daily operational inquiry volume."""

    query = """
        SELECT
            DATE(processed_timestamp) AS inquiry_date,
            COUNT(*) AS inquiry_count
        FROM operational_metrics
        WHERE processed_timestamp IS NOT NULL
        GROUP BY
            DATE(processed_timestamp)
        ORDER BY
            inquiry_date
    """

    trend_data = _read_query(query)

    if not trend_data.empty:
        trend_data["inquiry_date"] = pd.to_datetime(
            trend_data["inquiry_date"],
            errors="coerce",
        )
        trend_data = trend_data.dropna(
            subset=["inquiry_date"]
        )

    return trend_data


def get_confidence_by_category() -> pd.DataFrame:
    """Return average model confidence by actual category."""

    query = """
        SELECT
            c.category_name AS category,
            ROUND(
                AVG(om.confidence_score),
                4
            ) AS average_confidence
        FROM operational_metrics AS om
        JOIN categories AS c
            ON om.actual_category_id = c.category_id
        GROUP BY
            c.category_id,
            c.category_name
        ORDER BY
            average_confidence DESC,
            c.category_name
    """

    return _read_query(query)


def get_success_rate_by_category() -> pd.DataFrame:
    """Return retrieval success rate by actual category."""

    query = """
        SELECT
            c.category_name AS category,
            COUNT(*) AS total_inquiries,
            SUM(
                CASE
                    WHEN om.successful = 1 THEN 1
                    ELSE 0
                END
            ) AS successful_retrievals,
            ROUND(
                AVG(
                    CASE
                        WHEN om.successful = 1 THEN 1.0
                        ELSE 0.0
                    END
                ),
                4
            ) AS success_rate
        FROM operational_metrics AS om
        JOIN categories AS c
            ON om.actual_category_id = c.category_id
        GROUP BY
            c.category_id,
            c.category_name
        ORDER BY
            success_rate DESC,
            c.category_name
    """

    return _read_query(query)


def get_prediction_accuracy_by_category() -> pd.DataFrame:
    """Return classification accuracy by actual category."""

    query = """
        SELECT
            actual_category.category_name AS category,
            COUNT(*) AS total_inquiries,
            SUM(
                CASE
                    WHEN om.actual_category_id =
                         om.predicted_category_id
                    THEN 1
                    ELSE 0
                END
            ) AS correct_predictions,
            ROUND(
                AVG(
                    CASE
                        WHEN om.actual_category_id =
                             om.predicted_category_id
                        THEN 1.0
                        ELSE 0.0
                    END
                ),
                4
            ) AS prediction_accuracy
        FROM operational_metrics AS om
        JOIN categories AS actual_category
            ON om.actual_category_id =
               actual_category.category_id
        GROUP BY
            actual_category.category_id,
            actual_category.category_name
        ORDER BY
            prediction_accuracy DESC,
            actual_category.category_name
    """

    return _read_query(query)


def get_top_retrieved_documents(
    limit: int = 10,
) -> pd.DataFrame:
    """Return the most frequently retrieved knowledge documents."""

    if limit < 1:
        raise ValueError("The document limit must be at least 1.")

    query = """
        SELECT
            d.document_id,
            d.title AS document_title,
            c.category_name AS category,
            COUNT(*) AS retrieval_count,
            ROUND(
                AVG(om.confidence_score),
                4
            ) AS average_confidence,
            ROUND(
                AVG(
                    CASE
                        WHEN om.successful = 1 THEN 1.0
                        ELSE 0.0
                    END
                ),
                4
            ) AS success_rate
        FROM operational_metrics AS om
        JOIN documents AS d
            ON om.retrieved_document_id = d.document_id
        LEFT JOIN categories AS c
            ON d.category_id = c.category_id
        WHERE om.retrieved_document_id IS NOT NULL
        GROUP BY
            d.document_id,
            d.title,
            c.category_name
        ORDER BY
            retrieval_count DESC,
            d.title
        LIMIT ?
    """

    return _read_query(query, (limit,))


def get_category_performance_summary() -> pd.DataFrame:
    """Return combined operational performance metrics by category."""

    query = """
        SELECT
            actual_category.category_name AS category,
            COUNT(*) AS inquiry_count,
            ROUND(
                AVG(om.confidence_score),
                4
            ) AS average_confidence,
            ROUND(
                AVG(om.response_time_seconds),
                3
            ) AS average_response_time,
            ROUND(
                AVG(
                    CASE
                        WHEN om.successful = 1 THEN 1.0
                        ELSE 0.0
                    END
                ),
                4
            ) AS retrieval_success_rate,
            ROUND(
                AVG(
                    CASE
                        WHEN om.actual_category_id =
                             om.predicted_category_id
                        THEN 1.0
                        ELSE 0.0
                    END
                ),
                4
            ) AS prediction_accuracy
        FROM operational_metrics AS om
        JOIN categories AS actual_category
            ON om.actual_category_id =
               actual_category.category_id
        GROUP BY
            actual_category.category_id,
            actual_category.category_name
        ORDER BY
            inquiry_count DESC,
            actual_category.category_name
    """

    return _read_query(query)


def get_daily_performance_trends() -> pd.DataFrame:
    """Return daily volume and performance metrics."""

    query = """
        SELECT
            DATE(processed_timestamp) AS inquiry_date,
            COUNT(*) AS inquiry_count,
            ROUND(
                AVG(confidence_score),
                4
            ) AS average_confidence,
            ROUND(
                AVG(response_time_seconds),
                3
            ) AS average_response_time,
            ROUND(
                AVG(
                    CASE
                        WHEN successful = 1 THEN 1.0
                        ELSE 0.0
                    END
                ),
                4
            ) AS retrieval_success_rate,
            ROUND(
                AVG(
                    CASE
                        WHEN actual_category_id =
                             predicted_category_id
                        THEN 1.0
                        ELSE 0.0
                    END
                ),
                4
            ) AS prediction_accuracy
        FROM operational_metrics
        WHERE processed_timestamp IS NOT NULL
        GROUP BY
            DATE(processed_timestamp)
        ORDER BY
            inquiry_date
    """

    trend_data = _read_query(query)

    if not trend_data.empty:
        trend_data["inquiry_date"] = pd.to_datetime(
            trend_data["inquiry_date"],
            errors="coerce",
        )
        trend_data = trend_data.dropna(
            subset=["inquiry_date"]
        )

    return trend_data


def get_recent_operational_records(
    limit: int = 25,
) -> pd.DataFrame:
    """Return the most recent operational metric records."""

    if limit < 1:
        raise ValueError("The record limit must be at least 1.")

    query = """
        SELECT
            om.metric_id,
            om.inquiry_id,
            om.processed_timestamp,
            actual_category.category_name
                AS actual_category,
            predicted_category.category_name
                AS predicted_category,
            ROUND(
                om.confidence_score,
                4
            ) AS confidence_score,
            ROUND(
                om.response_time_seconds,
                3
            ) AS response_time_seconds,
            om.retrieved_document_id,
            d.title AS retrieved_document,
            CASE
                WHEN om.successful = 1 THEN 'Successful'
                ELSE 'Unsuccessful'
            END AS retrieval_status,
            CASE
                WHEN om.actual_category_id =
                     om.predicted_category_id
                THEN 'Correct'
                ELSE 'Incorrect'
            END AS prediction_status
        FROM operational_metrics AS om
        LEFT JOIN categories AS actual_category
            ON om.actual_category_id =
               actual_category.category_id
        LEFT JOIN categories AS predicted_category
            ON om.predicted_category_id =
               predicted_category.category_id
        LEFT JOIN documents AS d
            ON om.retrieved_document_id =
               d.document_id
        ORDER BY
            datetime(om.processed_timestamp) DESC,
            om.metric_id DESC
        LIMIT ?
    """

    return _read_query(query, (limit,))