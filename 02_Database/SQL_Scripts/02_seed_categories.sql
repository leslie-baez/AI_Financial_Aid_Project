-- ============================================================
-- Seed Categories
-- Run this after 01_create_database_and_tables.sql
-- ============================================================

USE financial_aid_ai;

INSERT INTO categories (category_id, category_name, description) VALUES
(1, 'FAFSA', 'Questions related to FAFSA completion, corrections, dependency, school codes, and application status.'),
(2, 'Verification', 'Questions related to verification selection, required documents, tax information, rejected forms, and conflicting information.'),
(3, 'SAP', 'Questions related to Satisfactory Academic Progress, GPA, pace, maximum timeframe, warning, dismissal, and appeals.'),
(4, 'Loans', 'Questions related to student loans, subsidized and unsubsidized loans, entrance counseling, MPN, loan limits, and repayment.'),
(5, 'Grants', 'Questions related to Pell Grants, state grants, grant eligibility, enrollment intensity, and grant adjustments.'),
(6, 'Scholarships', 'Questions related to scholarships, outside scholarships, scholarship checks, award posting, deadlines, and impact on aid.'),
(7, 'Disbursement', 'Questions related to financial aid disbursement, payment to student accounts, pending aid, delayed disbursement, and census.'),
(8, 'Refunds', 'Questions related to refunds, BankMobile or direct deposit, refund timelines, refund amount, and refund delays.');