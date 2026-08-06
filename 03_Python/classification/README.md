# Classification

This module contains the machine learning components responsible for classifying financial aid inquiries into predefined categories.

## Purpose

The classification model predicts the topic of a student's financial aid question before the retrieval system searches the knowledge base. The predicted category helps improve retrieval accuracy by narrowing the search space.

## Model

The baseline classifier uses:

- TF-IDF Vectorization
- Logistic Regression

The trained model and vectorizer are exported for use by the Streamlit application.

## Files

### train_classifier.py

Trains the classification model using the synthetic financial aid inquiry dataset, evaluates model performance, and saves the trained artifacts.

## Output

The training process generates:

- Trained classification model
- TF-IDF vectorizer
- Evaluation metrics
- Classification reports

These artifacts are used by the hybrid retrieval pipeline and the AidPilot application.