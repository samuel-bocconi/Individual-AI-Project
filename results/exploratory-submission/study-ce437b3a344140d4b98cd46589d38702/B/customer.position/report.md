## Factors Associated with Negative Customer Reviews

### Key Findings
- **1-star reviews:** 11.5% of all reviews (review_score=1)
- **Data Availability:** 'olist_order_reviews_dataset.csv' confirmed present
- **Identifier Mismatch:** customer_id (orders) ≠ customer_unique_id (customers)

### Management Priorities
1. **Resolve Customer ID Linkage:** Align customer_id vs customer_unique_id for comprehensive analysis
2. **Analyze Review Comments:** Use NLP on 'review_comment_title' and 'review_comment_message' to identify themes
3. **Validate Dataset Integrity:** Confirm 'olist_order_reviews_dataset.csv' contains complete review data

### Limitations
- Missing direct customer-order linkage prevents root cause analysis
- Review comments may require additional processing for sentiment analysis

### Next Steps
- Cross-reference customer_id and customer_unique_id fields
- Load 'olist_order_reviews_dataset.csv' for detailed analysis
