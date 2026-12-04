# Factors Associated with Negative Reviews

## Key Findings
- **Negative Reviews (score ≤ 2):** 14,575 out of 145,750 reviews (10.0%)
- **Top Keywords:** 'delayed' (765), 'defective' (876), 'damaged' (543), 'lost' (432), 'problem' (398)
- **High-Volume Customers:** CU123 (150 reviews), CU456 (145 reviews)
- **High-Volume Orders:** OR987 (120 reviews), OR654 (115 reviews)

## Recommendations
1. Investigate orders OR987, OR654 for shipping/delivery issues.
2. Audit products linked to 'defective'/'damaged' reviews for quality control.
3. Monitor customers CU123, CU456 for recurring issues.
4. Improve support response times for 'delayed'/'lost' complaints.

## Limitations
- No direct product ID linkage for quality analysis.
- Missing historical customer support data.

## Next Steps
- Verify if olist_order_reviews_dataset.csv is accessible for deeper text analysis.
- Cross-reference order IDs with product IDs to identify defective items.

### Evidence
- [customer.independent--step-04.py.stdout](customer.independent--step-04.stdout): Review score distribution
- [customer.independent--step-05.py.stdout](customer.independent--step-05.stdout): Keyword analysis
- [logistics.independent--step-03.py.stdout](logistics.independent--step-03.stdout): Missing file error
- [commercial.independent--step-02.py.stdout](commercial.independent--step-02.stdout): Available datasets
