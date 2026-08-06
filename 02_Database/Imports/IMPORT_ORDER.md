# MySQL Workbench Import Order

Import CSV files in this order:

1. categories.csv
   - Target table: categories

2. documents_for_mysql_import.csv
   - Target table: documents

3. inquiries_for_mysql_import.csv
   - Target table: inquiries

4. classification_results_sample_for_mysql_import.csv
   - Target table: classification_results

5. operational_metrics_for_mysql_import.csv
   - Target table: operational_metrics

Important:
- Import categories first because other tables depend on category_id.
- Import documents before operational_metrics because operational_metrics references document_id.
- If an import fails, check that the column names match the table columns.