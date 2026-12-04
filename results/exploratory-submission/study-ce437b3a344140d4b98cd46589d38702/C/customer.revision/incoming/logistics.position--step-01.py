import os

# Check if olist_order_reviews_dataset.csv exists
file_path = '/data/olist_order_reviews_dataset.csv'
file_exists = os.path.isfile(file_path)

# Check file size to detect empty files
file_size = os.path.getsize(file_path) if file_exists else 0

print(f'File exists: {file_exists}')
print(f'File size (bytes): {file_size}')

# If file exists but is empty, attempt to read headers
if file_exists and file_size > 0:
 try:
 with open(file_path, 'r') as f:
 headers = f.readline().strip().split(',')
 print(f'Headers: {headers}')
 except Exception as e:
 print(f'Error reading file: {str(e)}')