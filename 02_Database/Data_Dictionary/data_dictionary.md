# Data Dictionary

## Table: categories
Stores the official labels used for financial aid inquiry classification.

| Column | Type | Description |
|---|---|---|
| category_id | INT | Primary key |
| category_name | VARCHAR(50) | Category label, such as FAFSA or SAP |
| description | TEXT | Category definition |

## Table: documents
Stores public financial aid knowledge base documents.

| Column | Type | Description |
|---|---|---|
| document_id | VARCHAR(20) | Primary key |
| title | VARCHAR(255) | Document title |
| category_id | INT | Related financial aid category |
| source | VARCHAR(255) | Public source name |
| url | TEXT | Public source URL |
| content | TEXT | Cleaned source text or placeholder |
| date_added | DATE | Date added to corpus |

## Table: inquiries
Stores labeled synthetic financial aid inquiries.

| Column | Type | Description |
|---|---|---|
| inquiry_id | VARCHAR(20) | Primary key |
| inquiry_text | TEXT | Synthetic student inquiry |
| category_id | INT | Human-assigned true category |
| difficulty | VARCHAR(20) | Easy, Medium, or Hard |
| intent_type | VARCHAR(50) | Purpose of inquiry |
| keywords | TEXT | Helpful terms for preprocessing |
| source | VARCHAR(50) | Synthetic |
| review_status | VARCHAR(100) | Review flag |
| notes | TEXT | Dataset notes |

## Table: classification_results
Stores future machine learning model predictions.

| Column | Type | Description |
|---|---|---|
| result_id | INT | Primary key |
| inquiry_id | VARCHAR(20) | Inquiry being classified |
| predicted_category_id | INT | Model-predicted category |
| confidence_score | DECIMAL(5,3) | Model confidence |
| model_name | VARCHAR(100) | Name/version of model |
| prediction_time_seconds | DECIMAL(6,3) | Processing time |
| prediction_timestamp | DATETIME | Time prediction occurred |

## Table: operational_metrics
Stores synthetic operational records for dashboard analysis.

| Column | Type | Description |
|---|---|---|
| metric_id | VARCHAR(20) | Primary key |
| inquiry_id | VARCHAR(20) | Related inquiry |
| processed_timestamp | DATETIME | Time inquiry was processed |
| actual_category_id | INT | True category |
| predicted_category_id | INT | Predicted category |
| confidence_score | DECIMAL(5,3) | Confidence score |
| response_time_seconds | DECIMAL(6,3) | Response time |
| retrieved_document_id | VARCHAR(20) | Knowledge base document retrieved |
| successful | BOOLEAN | Whether prediction matched actual category |