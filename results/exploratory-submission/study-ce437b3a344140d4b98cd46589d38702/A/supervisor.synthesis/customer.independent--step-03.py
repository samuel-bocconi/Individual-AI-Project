import pandas as pd

# Define file paths
datasets = {
    'orders': '/data/olist_orders_dataset.csv',
    'customers': '/data/olist_customers_dataset.csv',
    'reviews': '/data/olist_order_reviews_dataset.csv'
}

# Print headers and row counts
for name, path in datasets.items():
    try:
        df = pd.read_csv(path, low_memory=False)
        print(f'\n{name}:\nHeaders: {df.columns.tolist()}\nRows: {len(df)}')
    except Exception as e:
        print(f'\n{name}: Error: {str(e)}')