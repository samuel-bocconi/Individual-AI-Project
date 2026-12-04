import pandas as pd

# Load review data
reviews = pd.read_csv('/data/olist_order_reviews_dataset.csv', low_memory=False)

# Define negative reviews (assuming scores ≤ 3)
negative_reviews = reviews[reviews['review_score'] <= 3]

# Calculate proportion of negative reviews
negative_proportion = len(negative_reviews) / len(reviews)

# Join with customer data
customers = pd.read_csv('/data/olist_customers_dataset.csv', low_memory=False)
review_customer = pd.merge(negative_reviews, customers, how='left', left_on='order_id', right_on='customer_id')

# Count negative reviews per customer
negative_per_customer = review_customer['customer_id'].value_counts() / len(negative_reviews)

# Output results
print(f'\nNegative review proportion: {negative_proportion:.1%}')
print(f'\nNegative reviews per customer (top 5):\n{negative_per_customer.head()}')