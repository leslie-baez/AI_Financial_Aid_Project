# Python Scripts

This directory contains the Python source code for the AidPilot capstone project. These scripts build the database, preprocess datasets, train and evaluate machine learning models, implement the retrieval system, and generate the project results displayed in the Streamlit application.

## Directory Structure

### classification

Contains scripts for training and evaluating the financial aid inquiry classification model using TF-IDF vectorization and Logistic Regression.

### data_preprocessing

Contains scripts used to clean, preprocess, and prepare datasets for model training and evaluation.

### retrieval

Contains the retrieval engine implementation, including semantic search, category-guided retrieval, hybrid retrieval, and knowledge base construction.

### testing

Contains scripts used to validate database integrity, classification performance, retrieval performance, and overall system functionality.

## Main Scripts

### build_database.py

Creates the SQLite database, imports project datasets, builds the knowledge base, generates synthetic operational records, and validates the completed database.

### classification/train_classifier.py

Trains the inquiry classification model and exports the trained artifacts used by the Streamlit application.

### retrieval/build_knowledge_base.py

Processes the public financial aid knowledge base and stores the documents within the project database.

### retrieval/hybrid_semantic_retrieval.py

Implements the hybrid retrieval pipeline by combining inquiry classification with semantic document retrieval.

## Workflow

The Python components follow this general workflow:

1. Build the project database.
2. Preprocess the datasets.
3. Train the classification model.
4. Build the knowledge base.
5. Evaluate classification and retrieval performance.
6. Launch the Streamlit application.

## Technology

- Python
- SQLite
- Pandas
- NumPy
- scikit-learn
- Sentence Transformers
- Matplotlib