import pandas as pd

# Load datasets
try:
    df_reviews = pd.read_csv('/data/olist_order_reviews_dataset.csv')
    df_customers = pd.read_csv('/data/olist_customers_dataset.csv')
    print('\nMerging reviews with customer data...')
    df_merged = df_reviews.merge(df_customers, how='left', on='customer_id')
    print('\nMerged data sample:')
    print(df_merged.head())
    print('\nUnique customer IDs in reviews:', df_reviews['customer_id'].nunique())
    print('Total unique customers in customers dataset:', df_customers['customer_id'].nunique())
except Exception as e:
    print(f'\nError merging datasets: {str(e)}')