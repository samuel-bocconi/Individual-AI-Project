## Factors Associated with Negative Customer Reviews

### Key Findings
- **1-star reviews:** 11.5% of all reviews (review_score=1)
- **Data Limitation:** Missing 'olist_order_reviews_dataset.csv' prevents analysis of review comments, creation dates, and order-customer linkage
- **Identifier Mismatch:** customer_id (orders) ≠ customer_unique_id (customers)

### Management Priorities
1. **Verify Dataset Availability:** Confirm existence of 'olist_order_reviews_dataset.csv' in /data
2. **Resolve Identifier Mismatch:** Align customer_id vs customer_unique_id for data integration
3. **Define Review Thresholds:** Validate 1-star classification criteria

### Limitations
- Unable to analyze review comments or temporal patterns
- Customer-order linkage incomplete due to identifier mismatch
- Review score distribution may be inaccurate due to data conflicts

### Next Steps
- Recheck file paths for missing datasets
- Confirm data linkage between orders and customers
- Validate review_score thresholds with stakeholders
