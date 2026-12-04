import pandas as pd
import os

# Check for alternative review-related tables
possible_tables = [
    '/data/reviews.csv',
    '/data/product_ratings.csv',
    '/data/order_feedback.csv',
    '/data/customer_reviews.csv'
]

results = []
for file in possible_tables:
    if os.path.exists(file):
        df = pd.read_csv(file)
        results.append({
            'file': file,
            'headers': list(df.columns),
            'row_count': len(df),
            'sample_data': df.head().to_dict()
        })
    else:
        results.append({
            'file': file,
            'error': 'File not found'
        })

print('Review-related tables:')
for res in results:
    if 'error' not in res:
        print(f"{res['file']}\nHeaders: {res['headers']}\nRows: {res['row_count']}\nSample data: {res['sample_data']}\n")
    else:
        print(f"{res['file']}\nError: {res['error']}\n")