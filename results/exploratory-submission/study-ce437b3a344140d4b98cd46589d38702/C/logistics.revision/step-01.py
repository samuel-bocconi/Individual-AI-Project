import pandas as pd

# Verify olist_order_reviews_dataset.csv existence and content
try:
    reviews_path = '/data/olist_order_reviews_dataset.csv'
    reviews_df = pd.read_csv(reviews_path)
    print(f"File {reviews_path} exists with {len(reviews_df)} rows")
    print("First 2 rows:")
    print(reviews_df.head(2))
except Exception as e:
    print(f"Error accessing {reviews_path}: {str(e)}")

# Check if reviews dataset is linked to orders/customers
if not reviews_df.empty:
    order_ids = pd.read_csv('/data/olist_orders_dataset.csv')['order_id']
    customer_ids = pd.read_csv('/data/olist_customers_dataset.csv')['customer_id']
    print(f"Unique order IDs in reviews: {set(reviews_df['order_id']).intersection(set(order_ids))}")
    print(f"Unique customer IDs in reviews: {set(reviews_df['customer_id']).intersection(set(customer_ids))}")