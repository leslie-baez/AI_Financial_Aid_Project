# Retrieval

This module implements the knowledge retrieval component of the AidPilot system.

## Purpose

The retrieval engine identifies the most relevant financial aid document for a user inquiry using semantic search techniques.

Three retrieval approaches are included:

- Semantic Retrieval
- Category-Guided Retrieval
- Hybrid Semantic Retrieval

The hybrid approach combines inquiry classification with semantic similarity and represents the primary retrieval method used by the Streamlit application.

## Main Scripts

### build_knowledge_base.py

Builds and validates the project knowledge base.

### semantic_retrieval.py

Implements semantic search using sentence embeddings.

### category_guided_retrieval.py

Performs retrieval using the predicted inquiry category to narrow the search space.

### hybrid_semantic_retrieval.py

Combines classification and semantic retrieval to improve retrieval accuracy.

## Output

The retrieval module produces evaluation metrics and validates retrieval performance against the project test set.