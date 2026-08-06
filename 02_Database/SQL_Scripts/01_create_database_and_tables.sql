-- ============================================================
-- AI-Assisted Financial Aid Inquiry Classification Project
-- Phase 2 Database Schema
-- Database: MySQL / MySQL Workbench
-- ============================================================

DROP DATABASE IF EXISTS financial_aid_ai;
CREATE DATABASE financial_aid_ai;
USE financial_aid_ai;

-- ------------------------------------------------------------
-- Table 1: categories
-- Purpose: Stores the official classification labels.
-- ------------------------------------------------------------
CREATE TABLE categories (
    category_id INT PRIMARY KEY,
    category_name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT
);

-- ------------------------------------------------------------
-- Table 2: documents
-- Purpose: Stores public financial aid knowledge base documents.
-- ------------------------------------------------------------
CREATE TABLE documents (
    document_id VARCHAR(20) PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    category_id INT NOT NULL,
    source VARCHAR(255),
    url TEXT,
    content TEXT,
    date_added DATE,
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

-- ------------------------------------------------------------
-- Table 3: inquiries
-- Purpose: Stores labeled synthetic financial aid inquiries.
-- ------------------------------------------------------------
CREATE TABLE inquiries (
    inquiry_id VARCHAR(20) PRIMARY KEY,
    inquiry_text TEXT NOT NULL,
    category_id INT NOT NULL,
    difficulty VARCHAR(20),
    intent_type VARCHAR(50),
    keywords TEXT,
    source VARCHAR(50),
    review_status VARCHAR(100),
    notes TEXT,
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

-- ------------------------------------------------------------
-- Table 4: classification_results
-- Purpose: Stores model predictions and confidence scores.
-- This table will become more important in Phase 3.
-- ------------------------------------------------------------
CREATE TABLE classification_results (
    result_id INT PRIMARY KEY,
    inquiry_id VARCHAR(20) NOT NULL,
    predicted_category_id INT NOT NULL,
    confidence_score DECIMAL(5,3),
    model_name VARCHAR(100),
    prediction_time_seconds DECIMAL(6,3),
    prediction_timestamp DATETIME,
    FOREIGN KEY (inquiry_id) REFERENCES inquiries(inquiry_id),
    FOREIGN KEY (predicted_category_id) REFERENCES categories(category_id)
);

-- ------------------------------------------------------------
-- Table 5: operational_metrics
-- Purpose: Supports dashboard development, reporting, and trend analysis.
-- ------------------------------------------------------------
CREATE TABLE operational_metrics (
    metric_id VARCHAR(20) PRIMARY KEY,
    inquiry_id VARCHAR(20) NOT NULL,
    processed_timestamp DATETIME,
    actual_category_id INT NOT NULL,
    predicted_category_id INT NOT NULL,
    confidence_score DECIMAL(5,3),
    response_time_seconds DECIMAL(6,3),
    retrieved_document_id VARCHAR(20),
    successful BOOLEAN,
    FOREIGN KEY (inquiry_id) REFERENCES inquiries(inquiry_id),
    FOREIGN KEY (actual_category_id) REFERENCES categories(category_id),
    FOREIGN KEY (predicted_category_id) REFERENCES categories(category_id),
    FOREIGN KEY (retrieved_document_id) REFERENCES documents(document_id)
);