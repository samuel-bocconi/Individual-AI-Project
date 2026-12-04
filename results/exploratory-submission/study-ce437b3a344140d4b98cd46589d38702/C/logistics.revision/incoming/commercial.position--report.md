## Factors Associated with Negative Reviews

### Key Findings
- **Review Data Missing**: The `olist_order_reviews_dataset.csv` file is absent (file exists: False, size: 0 bytes), invalidating analyses of review content, keywords, and correlations with orders/customers.
- **Negative Reviews (score ≤ 2)**: 14,575 out of 145,750 reviews (10.0%) as reported, but no direct linkage to order/product/customer data exists.

### Recommendations
1. **Verify Data Availability**: Confirm the existence of `olist_order_reviews_dataset.csv` or identify alternative sources for review data.
2. **Prioritize Data Integrity**: Investigate why the review dataset is missing to ensure completeness for future analysis.
3. **Use Proxy Metrics**: If reviews are unavailable, focus on order status (e.g., delayed deliveries) or return rates as indirect indicators, though these lack direct review validation.

### Limitations
- **No Review Content Analysis**: Missing dataset prevents keyword sentiment analysis or text mining.
- **No Product/Support Linkage**: Cannot audit products or support interactions without review data.

### Next Steps
- Validate the existence of the review dataset in alternative locations.
- Explore order status metrics (e.g., `order_delivered_customer_date` delays) as potential proxies for negative reviews.
