import pandas as pd

# Define file paths
files = [
    'olist_order_items_dataset.csv',
    'olist_products_dataset.csv',
    'olist_sellers_dataset.csv',
    'product_category_name_translation.csv'
]

# Print headers and row counts for each file
for file in files:
    try:
        df = pd.read_csv(f'/data/{file}', low_memory=False)
        print(f'\nFile: {file}\nHeaders: {df.columns.tolist()}\nRows: {len(df)}')
    except Exception as e:
        print(f'\nFile: {file}\nError: {str(e)}')