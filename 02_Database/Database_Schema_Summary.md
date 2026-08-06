# Phase 2 Database Schema Summary

The database uses five tables instead of three to create a stronger capstone foundation:

1. categories
   - Stores the official eight financial aid classification labels.

2. documents
   - Stores public financial aid knowledge base documents for retrieval.

3. inquiries
   - Stores the 2,000 synthetic labeled financial aid inquiries.

4. classification_results
   - Stores future model predictions, confidence scores, and processing times.

5. operational_metrics
   - Stores synthetic inquiry logs for dashboard development, trend analysis, and system evaluation.

This structure supports all future project phases:
- Phase 3: classification and retrieval
- Phase 4: dashboard and UI
- Phase 5: integration and testing
- Phase 6: final evaluation and reporting