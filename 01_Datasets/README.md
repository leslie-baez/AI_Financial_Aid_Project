# Datasets

This directory contains all datasets used by the AidPilot capstone project for model training, evaluation, knowledge retrieval, and operational analytics.

## Directory Structure

### Benchmarks

Contains publicly available benchmark datasets used to evaluate the inquiry classification model.

- **Banking77** – Intent classification dataset used for comparison and validation.
- **CLINC150** – Intent classification benchmark covering a wide range of user intents.

### FinancialAid

Contains the synthetic financial aid inquiry dataset developed specifically for this project.

- Original synthetic inquiry dataset
- Processed training and testing datasets

### KnowledgeBase

Contains the public financial aid documents used by the retrieval system.

Documents are organized by financial aid topic, including:

- FAFSA
- Verification
- SAP
- Direct Loans
- Pell Grant
- Scholarships
- Disbursement
- Refunds

The knowledge base is built entirely from publicly available financial aid information.

### Operational

Contains the synthetic operational dataset used to simulate inquiry processing and generate dashboard analytics.

## Data Privacy

All datasets included in this repository are either:

- Publicly available information
- Synthetic data created for research purposes

No personally identifiable student information (PII) or protected education records (FERPA) are included.