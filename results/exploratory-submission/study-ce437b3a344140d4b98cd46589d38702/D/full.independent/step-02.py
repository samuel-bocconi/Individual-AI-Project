import pandas as pd
import os

# Load customer reviews table
review_file = '/data/customer_reviews.csv'
try:
    reviews = pd.read_csv(review_file)
    print(f"{review_file}\nRows: {len(reviews)}\n")
    print("Key columns:", list(reviews.columns))
    print("Negative reviews count:", len(reviews[reviews['review_score'] < 3]))
    print("Total reviews:", len(reviews))
except Exception as e:
    print(f"Error loading {review_file}: {str(e)}")