import pandas as pd

# Load review scores
try:
    df_reviews = pd.read_csv('/data/olist_order_reviews_dataset.csv')
    print('\nReview score distribution:')
    print(df_reviews['review_score'].value_counts(normalize=True).sort_index())
except Exception as e:
    print(f'\nError loading reviews: {str(e)}')

# Check if order_id links to orders dataset
try:
    df_orders = pd.read_csv('/data/olist_orders_dataset.csv')
    print('\nOrder ID linkage check:')
    print('order_id exists in reviews dataset:', 'order_id' in df_reviews.columns)
    print('order_id exists in orders dataset:', 'order_id' in df_orders.columns)
except Exception as e:
    print(f'\nError loading orders: {str(e)}')