# Database

This directory contains the database resources used by the AidPilot capstone project, including the database schema, SQL scripts, import files, documentation, and supporting design artifacts.

## Directory Structure

### Backups

Contains archived versions of the SQLite database created during development and testing.

### Data_Dictionary

Contains documentation describing each database table, field, and its purpose within the system.

### ER_Diagram

Contains the Entity Relationship (ER) Diagram illustrating the database structure and relationships between tables.

### Imports

Contains CSV files used to populate the database during the build process.

### SQL_Scripts

Contains SQL scripts used to create, modify, and validate the database schema.

### Database_Schema_Summary.md

Provides a high-level overview of the database design, including the tables and relationships implemented for the project.

## Database Overview

The AidPilot database stores information used by the classification, retrieval, and analytics components of the system. The primary tables include:

- Categories
- Documents
- Inquiries
- Classification Results
- Operational Metrics

Together, these tables support inquiry classification, knowledge retrieval, system evaluation, and dashboard reporting.

## Database Creation

The SQLite database is automatically created and populated by the database build script located in:

```text
03_Python/build_database.py
```

Running the build script creates the database schema, imports the project datasets, builds the knowledge base, generates synthetic operational records, and validates the completed database.

## Technology

- SQLite
- SQL
- Python