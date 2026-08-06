"""Prepare the synthetic financial aid inquiry dataset for model training."""

import re
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

import matplotlib.pyplot as plt


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "01_Datasets"
    / "FinancialAid"
    / "synthetic_financial_aid_inquiries_2000.csv"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "01_Datasets"
    / "FinancialAid"
    / "Processed"
)

RESULTS_DIR = PROJECT_ROOT / "07_Results"


def clean_text(text: str) -> str:
    """Normalize inquiry text while preserving the words needed for classification."""

    text = str(text).lower()
    text = re.sub(r"[^a-z0-9\s']", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text


def main() -> None:
    """Load, clean, split, save, and validate the inquiry dataset."""

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {INPUT_FILE}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading validated inquiry dataset...")
    dataframe = pd.read_csv(INPUT_FILE)

    required_columns = {"Inquiry_ID", "Inquiry_Text", "Category"}

    missing_columns = required_columns.difference(dataframe.columns)

    if missing_columns:
        raise ValueError(
            f"Required columns are missing: {sorted(missing_columns)}"
        )

    print("Cleaning inquiry text...")

    processed = dataframe.copy()
    processed["Cleaned_Inquiry_Text"] = processed["Inquiry_Text"].apply(
        clean_text
    )

    empty_cleaned_rows = int(
        processed["Cleaned_Inquiry_Text"].eq("").sum()
    )

    train_data, test_data = train_test_split(
        processed,
        test_size=0.20,
        random_state=42,
        stratify=processed["Category"],
    )

    processed_file = OUTPUT_DIR / "financial_aid_inquiries_processed.csv"
    train_file = OUTPUT_DIR / "financial_aid_inquiries_train.csv"
    test_file = OUTPUT_DIR / "financial_aid_inquiries_test.csv"
    summary_file = RESULTS_DIR / "preprocessing_summary.txt"

    processed.to_csv(processed_file, index=False)
    train_data.to_csv(train_file, index=False)
    test_data.to_csv(test_file, index=False)

    train_counts = train_data["Category"].value_counts().sort_index()
    test_counts = test_data["Category"].value_counts().sort_index()

    category_counts = processed["Category"].value_counts().sort_index()

    plt.figure(figsize=(10, 6))
    category_counts.plot(kind="bar")

    plt.title("Distribution of Synthetic Financial Aid Inquiry Categories")
    plt.xlabel("Financial Aid Category")
    plt.ylabel("Number of Inquiries")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    chart_file = PROJECT_ROOT / "06_Screenshots" / "Category_Distribution.png"
    chart_file.parent.mkdir(parents=True, exist_ok=True)

    plt.savefig(chart_file, dpi=300, bbox_inches="tight")
    plt.close()    

    summary = [
        "PHASE 3 PREPROCESSING SUMMARY",
        "=" * 60,
        f"Original rows: {len(dataframe):,}",
        f"Processed rows: {len(processed):,}",
        f"Training rows: {len(train_data):,}",
        f"Testing rows: {len(test_data):,}",
        f"Empty cleaned inquiries: {empty_cleaned_rows}",
        f"Duplicate inquiry IDs: {processed['Inquiry_ID'].duplicated().sum()}",
        "",
        "TRAINING CATEGORY COUNTS",
        train_counts.to_string(),
        "",
        "TESTING CATEGORY COUNTS",
        test_counts.to_string(),
    ]

    summary_text = "\n".join(summary)
    summary_file.write_text(summary_text, encoding="utf-8")

    print("\n" + summary_text)

    print("\n" + "=" * 60)
    print("FILES CREATED")
    print("=" * 60)
    print(processed_file)
    print(train_file)
    print(test_file)
    print(summary_file)

    print("\nPreprocessing pipeline completed successfully.")


if __name__ == "__main__":
    main()
