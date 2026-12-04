# Factors Associated with Negative Customer Reviews

## Key Findings
- **1-star reviews:** 11.5% of all reviews (review_score=1)
- **Data Limitations:** Missing olist_order_reviews_dataset.csv prevents analysis
- **Customer Linkage:** customer_id mismatch between orders and customers datasets

## Management Priorities
1. **Validate Dataset Availability:** Confirm existence of olist_order_reviews_dataset.csv
2. **Resolve Identifier Mismatch:** Align customer_id vs customer_unique_id for data integration
3. **Define Review Thresholds:** Verify 1-star classification criteria

## Next Steps
- Recheck file paths for missing datasets
- Confirm data linkage between orders and customers
- Validate review_score thresholds for negative classification

## Limitations
- Unable to analyze review comments without full dataset
- Customer-order linkage incomplete due to identifier mismatch
- Review score distribution may be inaccurate due to data conflicts
