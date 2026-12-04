import os

# Check if olist_order_reviews_dataset.csv exists
file_path = '/data/olist_order_reviews_dataset.csv'
file_exists = os.path.isfile(file_path)

# Output result
dir_exists = 'exists' if file_exists else 'does not exist'
print(f'File {file_path} {dir_exists}')
print(f'Number of rows (if exists): {os.system(f'wc -l {file_path} 2>/dev/null')}')