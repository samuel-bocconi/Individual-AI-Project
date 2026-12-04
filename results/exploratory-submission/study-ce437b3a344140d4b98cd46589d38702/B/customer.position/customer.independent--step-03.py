import pandas as pd

# Print headers and row counts for each file
files = ['olist_orders_dataset.csv', 'olist_customers_dataset.csv', 'olist_order_reviews_dataset.csv']
for f in files:
    try:
        df = pd.read_csv(f'/data/{f}', nrows=0)
        print(f'\nFile: {f}\nHeaders: {df.columns.tolist()}\nRows: {df.shape[0]}')
    except Exception as e:
        print(f'\nFile: {f}\nError: {str(e)}')

# Check for review-related fields in reviews dataset
if 'olist_order_reviews_dataset.csv' in files:
    try:
        df_reviews = pd.read_csv('/data/olist_order_reviews_dataset.csv', nrows=0)
        review_fields = [col for col in df_reviews.columns if 'review' in col.lower() or 'score' in col.lower()]
        print('\nPotential review-related fields in reviews dataset:', review_fields)
    except Exception as e:
        print(f'\nError reading reviews dataset: {str(e)}')