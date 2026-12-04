# Negative Review Factors Analysis

## Key Findings
- **1-star reviews:** 11.5% of all reviews (review_score=1)
- **Data gap:** Missing 'olist_order_reviews_dataset.csv' prevents deeper analysis
- **Identifier mismatch:** customer_id (orders) ≠ customer_unique_id (customers)

## Management Priorities
1. **Verify review_score thresholds** for negative classification
2. **Resolve customer ID linkage** between orders and customers datasets
3. **Confirm dataset availability** for review analysis

## Limitations
- Review score distribution may be incomplete
- Missing customer-order linkage prevents root cause analysis
- No access to review comments or creation dates

## Next Steps
- Validate file paths for 'olist_order_reviews_dataset.csv'
- Confirm identifier consistency between datasets
- Reassess review_score thresholds with stakeholders
