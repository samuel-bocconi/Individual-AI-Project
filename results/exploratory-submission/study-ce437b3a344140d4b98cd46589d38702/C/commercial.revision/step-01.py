import pandas as pd

# Check file existence and content
file_path = '/data/olist_order_reviews_dataset.csv'
try:
    df = pd.read_csv(file_path)
    print(f'File exists: {file_path}, Rows: {len(df)}')
    print('First 2 rows:')
    print(df.head(2))
except Exception as e:
    print(f'Error loading {file_path}: {str(e)}')