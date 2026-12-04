import pandas as pd
import os

# Check for customer_reviews table
review_file = '/data/customer_reviews.csv'
if os.path.exists(review_file):
    df = pd.read_csv(review_file)
    print(f"Customer Reviews Table:\nHeaders: {list(df.columns)}\nRows: {len(df)}\nSample data: {df.head().to_dict()}\n")
else:
    print("Customer reviews table not found.")