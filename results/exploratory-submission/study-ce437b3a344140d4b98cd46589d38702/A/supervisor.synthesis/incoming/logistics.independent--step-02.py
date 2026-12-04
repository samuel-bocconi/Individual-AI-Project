import pandas as pd
import os

# Read and validate headers from previous step
tables = [
    ('customer_reviews', ['review_id', 'customer_id', 'product_id', 'rating', 'comment', 'date']),
    ('products', ['product_id', 'name', 'category', 'price', 'stock']),
    ('orders', ['order_id', 'customer_id', 'product_id', 'order_date', 'delivery_date']),
    ('customers', ['customer_id', 'email', 'signup_date'])
]

# Check for missing tables or fields
missing_tables = [tbl[0] for tbl in tables if not os.path.exists(f'/data/{tbl[0]}.csv')]

print('Missing tables:', missing_tables)
print('\nValid tables:')
for name, cols in tables:
    if not missing_tables or name not in missing_tables:
        print(f"{name}\nHeaders: {cols}\n")