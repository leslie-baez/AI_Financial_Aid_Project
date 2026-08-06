# ER Diagram

```mermaid
erDiagram
    CATEGORIES ||--o{ DOCUMENTS : categorizes
    CATEGORIES ||--o{ INQUIRIES : labels
    CATEGORIES ||--o{ CLASSIFICATION_RESULTS : predicts
    CATEGORIES ||--o{ OPERATIONAL_METRICS : tracks_actual
    DOCUMENTS ||--o{ OPERATIONAL_METRICS : retrieved
    INQUIRIES ||--o{ CLASSIFICATION_RESULTS : classified_by
    INQUIRIES ||--o{ OPERATIONAL_METRICS : measured_by

    CATEGORIES {
        INT category_id PK
        VARCHAR category_name
        TEXT description
    }

    DOCUMENTS {
        VARCHAR document_id PK
        VARCHAR title
        INT category_id FK
        VARCHAR source
        TEXT url
        TEXT content
        DATE date_added
    }

    INQUIRIES {
        VARCHAR inquiry_id PK
        TEXT inquiry_text
        INT category_id FK
        VARCHAR difficulty
        VARCHAR intent_type
        TEXT keywords
        VARCHAR source
        VARCHAR review_status
        TEXT notes
    }

    CLASSIFICATION_RESULTS {
        INT result_id PK
        VARCHAR inquiry_id FK
        INT predicted_category_id FK
        DECIMAL confidence_score
        VARCHAR model_name
        DECIMAL prediction_time_seconds
        DATETIME prediction_timestamp
    }

    OPERATIONAL_METRICS {
        VARCHAR metric_id PK
        VARCHAR inquiry_id FK
        DATETIME processed_timestamp
        INT actual_category_id FK
        INT predicted_category_id FK
        DECIMAL confidence_score
        DECIMAL response_time_seconds
        VARCHAR retrieved_document_id FK
        BOOLEAN successful
    }
```