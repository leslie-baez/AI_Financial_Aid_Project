-- ============================================================
-- Phase 2 Validation Queries
-- Use these after importing CSV files through MySQL Workbench.
-- ============================================================

USE financial_aid_ai;

-- 1. Confirm categories loaded
SELECT * FROM categories;

-- 2. Count inquiries
SELECT COUNT(*) AS total_inquiries
FROM inquiries;

-- 3. Count inquiries by category
SELECT 
    c.category_name,
    COUNT(i.inquiry_id) AS inquiry_count
FROM categories c
LEFT JOIN inquiries i
    ON c.category_id = i.category_id
GROUP BY c.category_name
ORDER BY c.category_name;

-- 4. Preview sample inquiries
SELECT
    i.inquiry_id,
    i.inquiry_text,
    c.category_name,
    i.difficulty,
    i.intent_type
FROM inquiries i
JOIN categories c
    ON i.category_id = c.category_id
LIMIT 25;

-- 5. Confirm knowledge base documents
SELECT
    d.document_id,
    d.title,
    c.category_name,
    d.source,
    d.url
FROM documents d
JOIN categories c
    ON d.category_id = c.category_id;

-- 6. Confirm operational dataset size
SELECT COUNT(*) AS total_operational_records
FROM operational_metrics;

-- 7. Dashboard-ready category volume query
SELECT
    c.category_name,
    COUNT(o.metric_id) AS inquiry_volume,
    ROUND(AVG(o.confidence_score), 3) AS avg_confidence,
    ROUND(AVG(o.response_time_seconds), 3) AS avg_response_time,
    ROUND(AVG(o.successful) * 100, 2) AS estimated_accuracy_percent
FROM operational_metrics o
JOIN categories c
    ON o.actual_category_id = c.category_id
GROUP BY c.category_name
ORDER BY inquiry_volume DESC;