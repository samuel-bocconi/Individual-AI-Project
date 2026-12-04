import pandas as pd
import os

# Load customer_reviews
df_reviews = pd.read_csv('/data/customer_reviews.csv')
print(f"Customer Reviews: {len(df_reviews)} rows")

# Clean and engineer features
# Define negative reviews as score <= 3
 df_reviews['negative_review'] = df_reviews['review_score'] <= 3

# Check for missing values
missing_values = df_reviews.isnull().sum().sort_values(ascending=False)
print("\nMissing values:")
print(missing_values[missing_values > 0])

# Sample data preview
df_reviews.head().to_markdown(index=False, bold_header=True)