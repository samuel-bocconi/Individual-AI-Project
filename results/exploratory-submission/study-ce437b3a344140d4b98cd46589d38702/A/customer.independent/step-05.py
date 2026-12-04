import pandas as pd

# Load necessary datasets
reviews = pd.read_csv('/data/olist_order_reviews_dataset.csv', low_memory=False)
orders = pd.read_csv('/data/olist_orders_dataset.csv', low_memory=False)
customers = pd.read_csv('/data/olist_customers_dataset.csv', low_memory=False)

# Filter negative reviews (score ≤3)
negative_reviews = reviews[reviews['review_score'] <= 3]

# Link reviews to customers via orders
review_order = pd.merge(negative_reviews, orders, how='left', left_on='order_id', right_on='order_id')
review_customer = pd.merge(review_order, customers, how='left', left_on='customer_id', right_on='customer_id')

# Calculate negative reviews per customer
negative_per_customer = review_customer['customer_id'].value_counts() / len(negative_reviews)

# Output results
print(f'\nNegative review proportion: {len(negative_reviews)/len(reviews):.1%}')
print(f'\nNegative reviews per customer (top 5):\n{negative_per_customer.head()}')