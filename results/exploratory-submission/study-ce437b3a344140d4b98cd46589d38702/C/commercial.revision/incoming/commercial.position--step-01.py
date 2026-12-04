import os

# Check if olist_order_reviews_dataset.csv exists
file_path = '/data/olist_order_reviews_dataset.csv'
file_exists = os.path.isfile(file_path)

# Check file size to detect empty files
file_size = os.path.getsize(file_path) if file_exists else 0

print(f'File exists: {file_exists}')
print(f'File size (bytes): {file_size}')
print(f'Expected headers: review_id,order_id,review_score,review_comment_title,review_comment_message,review_creation_date,review_answer_timestamp')