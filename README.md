# AidPilot

### An AI-Powered Financial Aid Inquiry Classification and Knowledge Retrieval System

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Streamlit](https://img.shields.io/badge/Framework-Streamlit-red)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57)
![License](https://img.shields.io/badge/License-MIT-green)

![AidPilot](06_Screenshots/Streamlit/Ask_AidPilot/Ask_AidPilot_Search.png)

AidPilot is a proof-of-concept application that uses machine learning and semantic search to classify financial aid inquiries and retrieve relevant information from a curated knowledge base. Developed as a graduate capstone project, it demonstrates how artificial intelligence can support higher education while using only public documentation and synthetic data.

---

## Table of Contents

- [Overview](#overview)
- [Why AidPilot?](#why-aidpilot)
- [Project Highlights](#project-highlights)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Project Structure](#project-structure)
- [Technology Stack](#technology-stack)
- [Installation](#installation)
- [Running the Application](#running-the-application)
- [Using AidPilot](#using-aidpilot)
- [Sample Screenshots](#sample-screenshots)
- [Project Results](#project-results)
- [Future Enhancements](#future-enhancements)
- [Data Privacy](#data-privacy)
- [License](#license)
- [Author](#author)

---

## Overview

AidPilot is a proof-of-concept application developed as part of a Master of Science in Computer Science capstone project at Angelo State University.

The project demonstrates how artificial intelligence can assist higher education institutions by automatically classifying financial aid inquiries and retrieving relevant information from a curated knowledge base.

The system combines machine learning, semantic search, and an interactive Streamlit interface to help users locate accurate financial aid information more efficiently.

To protect student privacy, AidPilot was developed exclusively using publicly available financial aid resources and synthetic inquiry data. No personally identifiable information (PII) or institutional student records were used during development.

---

## Why AidPilot?

Financial aid offices receive thousands of recurring questions each year regarding eligibility, verification, disbursements, loans, scholarships, and academic progress requirements. Locating accurate information quickly can improve both the student experience and operational efficiency.

AidPilot explores how artificial intelligence can support this process by automatically classifying financial aid inquiries and retrieving relevant information from trusted public resources. While developed as a proof of concept, the project demonstrates how AI technologies can be applied to real-world challenges in higher education.

---

## Project Highlights

- AI-assisted financial aid inquiry classification
- Semantic and hybrid knowledge retrieval
- Interactive Streamlit application with multiple workspaces
- Advisor Dashboard for operational insights
- Operations Dashboard for system evaluation
- SQLite knowledge base
- Synthetic dataset containing 2,000 labeled financial aid inquiries
- Performance evaluation using multiple testing methodologies
- Developed exclusively with publicly available documentation and synthetic data

---

## Key Features

- Automatically classifies financial aid inquiries into predefined categories.
- Retrieves relevant information using semantic similarity and hybrid retrieval techniques.
- Interactive Streamlit interface for searching and exploring financial aid information.
- Advisor Dashboard providing operational metrics and inquiry insights.
- Operations Dashboard for monitoring classification, retrieval, and system performance.
- SQLite database for lightweight knowledge management.
- Modular architecture designed for future expansion and integration.

---

## System Architecture

AidPilot consists of five primary components:

1. **User Interface Layer**
   - Streamlit application
   - Interactive dashboards
   - Inquiry submission interface

2. **Inquiry Classification Engine**
   - Text preprocessing pipeline
   - TF-IDF vectorization
   - Logistic Regression classifier

3. **Knowledge Retrieval Engine**
   - Semantic similarity search
   - Hybrid retrieval strategy
   - Category-guided retrieval

4. **Database Layer**
   - SQLite knowledge base
   - Inquiry storage
   - Classification results
   - Operational metrics

5. **Analytics and Reporting**
   - Advisor Dashboard
   - Operations Dashboard
   - Performance evaluation reports

### System Architecture Diagram

![System Architecture](06_Screenshots/Architecture/System_Architecture.png)

---

## Project Structure

```text
AidPilot/
│
├── 01_Datasets/          Public documents, synthetic datasets, and benchmark datasets
├── 02_Database/          SQLite database schema and imports
├── 03_Python/            Classification, retrieval, preprocessing, and testing
├── 04_Streamlit_App/     Streamlit application and dashboards
├── 05_Documentation/     Project reports and supporting documentation
├── 06_Screenshots/       Architecture diagrams and application screenshots
├── 07_Results/           Evaluation metrics and testing outputs
│
├── README.md
├── requirements.txt
└── .gitignore
```

Each project folder contains its own README describing its purpose and contents.

---

## Technology Stack

| Category                    | Technologies                              |
|-----------------------------|-------------------------------------------|
| Programming Language        | Python 3.13                               |
| Machine Learning            | Scikit-learn, TF-IDF, Logistic Regression |
| Natural Language Processing | NLTK, Sentence Transformers               |
| Database                    | SQLite                                    |
| User Interface              | Streamlit                                 |
| Data Processing             | Pandas, NumPy                             |
| Development Tools           | Visual Studio Code, Git, GitHub           |


---

## Installation

Clone the repository:

```bash
git clone https://github.com/leslie-baez/AidPilot.git
```

Navigate to the project directory:

```bash
cd AidPilot
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment.

### Windows

```bash
venv\Scripts\activate
```

### macOS / Linux

```bash
source venv/bin/activate
```

Install the required packages:

```bash
pip install -r requirements.txt
```

---

## Running the Application

Create the SQLite database:

```bash
python 03_Python/create_database.py
```

Train the classification model:

```bash
python 03_Python/classification/train_classifier.py
```

Launch the Streamlit application:

```bash
streamlit run 04_Streamlit_App/app.py
```

---

## Using AidPilot

AidPilot provides three primary workspaces.

### Ask AidPilot

Submit a financial aid question and receive:

- Predicted inquiry category
- Relevant knowledge base information
- Source document references

### Advisor Dashboard

View operational insights including:

- Inquiry distribution
- Category trends
- Dashboard insights
- Advisor actions

### Operations Dashboard

Monitor overall system performance through:

- Classification evaluation
- Retrieval validation
- System testing
- Performance summaries

---

## Sample Screenshots

### Ask AidPilot

![Ask AidPilot](06_Screenshots/Streamlit/Ask_AidPilot/Ask_AidPilot_Search.png)

---

### Advisor Dashboard

![Advisor Dashboard](06_Screenshots/Streamlit/Advisor_Dashboard/Advisor_Dashboard.png)

---

### Operations Dashboard

![Operations Dashboard](06_Screenshots/Streamlit/Operations/Operations.png)

Additional screenshots are available throughout the `06_Screenshots` directory.

---

## Project Results

AidPilot was evaluated using synthetic financial aid inquiries and publicly available financial aid documentation.

Evaluation artifacts include:

- Classification metrics
- Classification reports
- Confusion matrices
- Prediction results
- Semantic retrieval evaluation
- Hybrid retrieval evaluation
- Category-guided retrieval evaluation
- Dataset validation
- Unit testing
- Integration testing
- Automated testing
- Performance testing

Complete evaluation artifacts are available in the `07_Results` directory.

---

## Future Enhancements

Potential future enhancements include:

- Support for larger institutional knowledge bases
- Integration with vector databases
- Retrieval-Augmented Generation (RAG) using large language models
- Additional machine learning models for intent classification
- Real-time analytics dashboards
- Administrative tools for knowledge base management
- Secure authentication and role-based access control
- REST API for institutional integration

---

## Data Privacy

AidPilot was developed exclusively using publicly available financial aid documentation and synthetic inquiry data.

No personally identifiable information (PII), student records, or institutional data were used during development.

---

## Copyright

Copyright © 2026 Leslie Baez.

This repository is provided for portfolio and educational purposes. Unauthorized redistribution or reuse of substantial portions of this work is not permitted without prior written permission from the author.

---

## Author

**Leslie Baez**

Master of Science in Computer Science  
Angelo State University

Capstone Project — Summer 2026

GitHub: https://github.com/leslie-baez