import pandas as pd
import os

# Find the correct customer reviews file
dirs = [os.path.join('/data', d) for d in os.listdir('/data') if os.path.isdir(os.path.join('/data', d))]
files = [os.path.join(d, f) for d in dirs for f in os.listdir(d) if f.endswith('.csv')]

# Filter files containing 'customer_reviews'
customer_reviews_files = [f for f in files if 'customer_reviews' in f]

print('Identified customer reviews files:')
for file in customer_reviews_files:
    print(file)

# Attempt to load the first matching file
df_reviews = pd.read_csv(customer_reviews_files[0])
print(f"\nLoaded {len(df_reviews)} rows from {customer_reviews_files[0]}")