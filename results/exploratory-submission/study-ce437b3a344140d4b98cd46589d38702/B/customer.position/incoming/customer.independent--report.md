## Factors Associated with Negative Customer Reviews

### Key Findings
- **1-star reviews (negative):** 15.8% of all reviews (score=1)
- **Review comments:** Contains qualitative feedback in `review_comment_title` and `review_comment_message`
- **Data limitations:** Missing direct customer-order linkage due to inconsistent identifiers

### Management Priorities
1. **Improve 1-star review resolution:** Focus on root causes of extreme dissatisfaction
2. **Analyze review comments:** Use NLP to identify common themes in negative feedback
3. **Data integration:** Resolve customer_id vs customer_unique_id mismatch for comprehensive analysis

### Next Steps
- Validate review_score thresholds for negative classification
- Explore sentiment analysis of review comments
- Confirm data linkage between orders and customers datasets
